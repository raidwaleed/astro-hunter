"""Shared HTTP and TAP (sync + async + chunked) client with retries and proxy diagnostics."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import io
import random
import re
import time
from typing import Any, Callable, Iterable
import xml.etree.ElementTree as ET

from astropy.io.votable import parse_single_table
import pandas as pd
import requests

from .config import (
    DEFAULT_ASYNC_TIMEOUT_S,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TAP_TIMEOUT_S,
    USER_AGENT,
)

RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({429, 502, 503, 504})
_JOB_ID_RE = re.compile(r"<(?:\w+:)?jobId>([^<]+)</(?:\w+:)?jobId>")
_PHASE_RE = re.compile(r"<(?:\w+:)?phase>([^<]+)</(?:\w+:)?phase>")
_ERROR_MSG_RE = re.compile(r"<(?:\w+:)?message>(.*?)</(?:\w+:)?message>", re.DOTALL)
_ERROR_SUMMARY_RE = re.compile(r"<(?:\w+:)?errorSummary\b[^>]*>(.*?)</(?:\w+:)?errorSummary>", re.DOTALL)


class SandboxNetworkBlockedError(RuntimeError):
    """Raised immediately when the sandbox outbound proxy returns 403 policy block."""


class TapQueryError(RuntimeError):
    """Raised when a TAP sync/async query fails with a non-retryable error."""


@dataclass
class ChunkedQueryResult:
    """Result bundle for chunked TAP queries."""

    df: pd.DataFrame
    queries: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


_SHARED_SESSION: requests.Session | None = None


def create_session(user_agent: str = USER_AGENT) -> requests.Session:
    """Create a configured requests.Session with the canonical User-Agent."""
    session = requests.Session()
    session.headers.update({"User-Agent": user_agent})
    return session


def get_shared_session() -> requests.Session:
    """Return process-wide shared requests.Session."""
    global _SHARED_SESSION
    if _SHARED_SESSION is None:
        _SHARED_SESSION = create_session()
    return _SHARED_SESSION


def is_sandbox_policy_block(response: requests.Response) -> bool:
    """Detect sandbox proxy 403 policy blocks without treating normal 403s identically."""
    if response.status_code != 403:
        return False
    body = (response.text or "").lower()
    return "not allowed by policy" in body


def _parse_retry_after(header_val: str | None) -> float | None:
    if not header_val:
        return None
    text = header_val.strip()
    try:
        delay = float(text)
        return max(0.0, delay)
    except ValueError:
        pass
    try:
        dt = parsedate_to_datetime(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = (dt - datetime.now(timezone.utc)).total_seconds()
        return max(0.0, delta)
    except (TypeError, ValueError):
        return None


def request_with_retry(
    method: str,
    url: str,
    *,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_TAP_TIMEOUT_S,
    max_attempts: int = DEFAULT_MAX_RETRIES,
    sleep_fn: Callable[[float], None] = time.sleep,
    jitter_fn: Callable[[float, float], float] = random.uniform,
    **kwargs: Any,
) -> requests.Response:
    """Execute an HTTP request with exponential backoff and immediate sandbox-403 detection."""
    sess = session or get_shared_session()
    headers = dict(kwargs.pop("headers", {}) or {})
    headers.setdefault("User-Agent", USER_AGENT)

    last_exc: Exception | None = None
    attempts = max(1, int(max_attempts))

    for attempt in range(attempts):
        try:
            resp = sess.request(method=method.upper(), url=url, headers=headers, timeout=timeout, **kwargs)
        except (requests.ConnectionError, requests.ReadTimeout, requests.Timeout) as exc:
            last_exc = exc
            if attempt + 1 >= attempts:
                raise TapQueryError(
                    f"HTTP {method.upper()} {url} failed after {attempts} attempts: {exc}"
                ) from exc
            delay = (2 ** attempt) + jitter_fn(0.0, 0.5)
            sleep_fn(delay)
            continue

        if is_sandbox_policy_block(resp):
            raise SandboxNetworkBlockedError(
                f"Outbound network blocked by sandbox proxy policy (HTTP 403) for {url}: "
                f"{(resp.text or '').strip()[:240]}"
            )

        if resp.status_code in RETRYABLE_STATUS_CODES:
            if attempt + 1 >= attempts:
                raise TapQueryError(
                    f"HTTP {resp.status_code} from {url} after {attempts} attempts: "
                    f"{(resp.text or '').strip()[:240]}"
                )
            retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
            delay = retry_after if retry_after is not None else (2 ** attempt) + jitter_fn(0.0, 0.5)
            sleep_fn(delay)
            continue

        if resp.status_code >= 400:
            raise TapQueryError(
                f"HTTP {resp.status_code} client/server error from {url}: "
                f"{(resp.text or '').strip()[:400]}"
            )

        return resp

    raise TapQueryError(f"HTTP {method.upper()} {url} exhausted retries: {last_exc}")


def parse_tap_response(resp: requests.Response, output_format: str = "csv") -> pd.DataFrame:
    """Parse a TAP response body (csv, tsv, votable, or json) into a DataFrame."""
    fmt = output_format.lower().strip()
    if fmt == "csv":
        text = (resp.text or "").strip()
        if not text:
            return pd.DataFrame()
        return pd.read_csv(io.StringIO(text))
    if fmt == "tsv":
        text = (resp.text or "").strip()
        if not text:
            return pd.DataFrame()
        return pd.read_csv(io.StringIO(text), sep="\t")
    if fmt in {"votable", "xml"}:
        content = resp.content or b""
        if not content.strip():
            return pd.DataFrame()
        table = parse_single_table(io.BytesIO(content)).to_table(use_names_over_ids=True)
        return table.to_pandas()
    if fmt == "json":
        payload = resp.json()
        if isinstance(payload, dict) and "data" in payload and "metadata" in payload:
            cols = [m.get("name", f"col_{i}") for i, m in enumerate(payload["metadata"])]
            return pd.DataFrame(payload["data"], columns=cols)
        if isinstance(payload, list):
            return pd.DataFrame(payload)
        return pd.DataFrame(payload)
    raise ValueError(f"Unsupported TAP output format: {output_format}")


def _to_sync_url(endpoint: str) -> str:
    return re.sub(r"/async/?$", "/sync", endpoint.rstrip("/"))


def _to_async_url(endpoint: str) -> str:
    return re.sub(r"/sync/?$", "/async", endpoint.rstrip("/"))


def run_tap_sync(
    adql: str,
    endpoint: str,
    *,
    fallback_endpoints: Iterable[str] = (),
    output_format: str = "csv",
    timeout: float = DEFAULT_TAP_TIMEOUT_S,
    session: requests.Session | None = None,
    extra_params: dict[str, Any] | None = None,
    max_attempts: int = DEFAULT_MAX_RETRIES,
    sleep_fn: Callable[[float], None] = time.sleep,
    return_meta: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, dict[str, Any]]:
    """Execute a synchronous ADQL query against /tap/sync with fallback mirror support."""
    candidates = [_to_sync_url(endpoint), *(_to_sync_url(fb) for fb in fallback_endpoints)]
    payload = {
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": output_format,
        "QUERY": adql,
    }
    if extra_params:
        payload.update(extra_params)

    last_error: Exception | None = None
    for url in candidates:
        t0 = time.monotonic()
        try:
            resp = request_with_retry(
                "POST",
                url,
                data=payload,
                session=session,
                timeout=timeout,
                max_attempts=max_attempts,
                sleep_fn=sleep_fn,
            )
            df = parse_tap_response(resp, output_format=output_format)
            elapsed = round(time.monotonic() - t0, 3)
            meta = {
                "endpoint": url,
                "mode": "sync",
                "adql_or_params": adql.strip(),
                "rows_returned": int(len(df)),
                "elapsed_s": elapsed,
            }
            df.attrs["tap_meta"] = meta
            return (df, meta) if return_meta else df
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            last_error = exc
            continue

    raise TapQueryError(f"All TAP sync endpoints failed ({candidates}): {last_error}") from last_error


def _extract_uws_job_url(async_url: str, resp: requests.Response) -> str:
    location = resp.headers.get("Location")
    if location:
        return location.rstrip("/")
    if resp.url and resp.url.rstrip("/") != async_url.rstrip("/"):
        return resp.url.rstrip("/")
    match = _JOB_ID_RE.search(resp.text or "")
    if match:
        job_id = match.group(1).strip()
        return f"{async_url.rstrip('/')}/{job_id}"
    raise TapQueryError(f"Could not determine UWS job URL from {async_url} response: {resp.text[:300]}")


def _extract_uws_phase(text: str) -> str:
    stripped = (text or "").strip()
    if stripped in {"PENDING", "QUEUED", "EXECUTING", "COMPLETED", "ERROR", "ABORTED", "UNKNOWN", "HELD", "SUSPENDED"}:
        return stripped
    match = _PHASE_RE.search(stripped)
    if match:
        return match.group(1).strip().upper()
    try:
        root = ET.fromstring(stripped)
        for elem in root.iter():
            if elem.tag.endswith("phase") and elem.text:
                return elem.text.strip().upper()
    except ET.ParseError:
        pass
    return stripped.upper()


def _extract_uws_error_detail(job_xml: str) -> str:
    """Extract informative error text from UWS job XML (errorSummary/message or fallback slice)."""
    xml_text = (job_xml or "").strip()
    if not xml_text:
        return "empty UWS response"

    parts: list[str] = []
    try:
        root = ET.fromstring(xml_text)
        for elem in root.iter():
            tag_local = elem.tag.split("}", 1)[-1]
            if tag_local == "errorSummary":
                summary_texts = [t.strip() for t in elem.itertext() if t and t.strip()]
                if summary_texts:
                    parts.append(" ".join(summary_texts))
                err_type = elem.attrib.get("type")
                if err_type:
                    parts.append(f"type={err_type}")
            elif tag_local == "message" and elem.text and elem.text.strip():
                msg = elem.text.strip()
                if msg not in " ".join(parts):
                    parts.append(msg)
    except ET.ParseError:
        pass

    if parts:
        return "; ".join(parts)[:800]

    msg_match = _ERROR_MSG_RE.search(xml_text)
    if msg_match and msg_match.group(1).strip():
        return re.sub(r"<[^>]+>", " ", msg_match.group(1)).strip()[:800]

    summary_match = _ERROR_SUMMARY_RE.search(xml_text)
    if summary_match:
        cleaned = re.sub(r"<[^>]+>", " ", summary_match.group(1)).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        if cleaned:
            return cleaned[:800]

    idx = xml_text.lower().find("errorsummary")
    if idx != -1:
        return xml_text[max(0, idx - 20) : idx + 780]
    return xml_text[:800]


def _extract_uws_result_url(job_url: str, job_xml: str) -> str:
    try:
        root = ET.fromstring(job_xml)
        for elem in root.iter():
            if elem.tag.endswith("result"):
                for attr_name, attr_val in elem.attrib.items():
                    if attr_name.endswith("href") and attr_val:
                        return attr_val
    except ET.ParseError:
        pass
    return f"{job_url.rstrip('/')}/results/result"


def run_tap_async(
    adql: str,
    endpoint: str,
    *,
    fallback_endpoints: Iterable[str] = (),
    output_format: str = "csv",
    timeout: float = DEFAULT_ASYNC_TIMEOUT_S,
    poll_interval: float = 2.0,
    max_poll_time: float = 300.0,
    session: requests.Session | None = None,
    extra_params: dict[str, Any] | None = None,
    max_attempts: int = DEFAULT_MAX_RETRIES,
    sleep_fn: Callable[[float], None] = time.sleep,
    return_meta: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, dict[str, Any]]:
    """Submit an asynchronous UWS TAP job, poll until COMPLETED, and fetch results."""
    candidates = [_to_async_url(endpoint), *(_to_async_url(fb) for fb in fallback_endpoints)]
    payload = {
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": output_format,
        "QUERY": adql,
        "PHASE": "RUN",
    }
    if extra_params:
        payload.update(extra_params)

    last_error: Exception | None = None
    for async_url in candidates:
        t0 = time.monotonic()
        try:
            submit_resp = request_with_retry(
                "POST",
                async_url,
                data=payload,
                session=session,
                timeout=timeout,
                max_attempts=max_attempts,
                sleep_fn=sleep_fn,
            )
            job_url = _extract_uws_job_url(async_url, submit_resp)
            phase = _extract_uws_phase(submit_resp.text or "")
            job_xml = submit_resp.text or ""

            if phase not in {"COMPLETED", "ERROR", "ABORTED"}:
                # Ensure job is started if server ignored PHASE=RUN during submission
                if phase == "PENDING":
                    request_with_retry(
                        "POST",
                        f"{job_url}/phase",
                        data={"PHASE": "RUN"},
                        session=session,
                        timeout=timeout,
                        max_attempts=max_attempts,
                        sleep_fn=sleep_fn,
                    )

                elapsed_poll = 0.0
                current_wait = max(0.05, float(poll_interval))
                while True:
                    status_resp = request_with_retry(
                        "GET",
                        job_url,
                        session=session,
                        timeout=timeout,
                        max_attempts=max_attempts,
                        sleep_fn=sleep_fn,
                    )
                    job_xml = status_resp.text or ""
                    phase = _extract_uws_phase(job_xml)
                    if phase in {"COMPLETED", "ERROR", "ABORTED"}:
                        break
                    if elapsed_poll >= max_poll_time:
                        raise TapQueryError(
                            f"UWS TAP async job timed out after {max_poll_time}s at phase={phase}: {job_url}"
                        )
                    sleep_fn(current_wait)
                    elapsed_poll += current_wait
                    current_wait = min(current_wait * 1.5, 15.0)

            if phase in {"ERROR", "ABORTED"}:
                detail = _extract_uws_error_detail(job_xml)
                raise TapQueryError(f"UWS TAP async job ended with {phase} ({job_url}): {detail}")

            result_url = _extract_uws_result_url(job_url, job_xml)
            result_resp = request_with_retry(
                "GET",
                result_url,
                session=session,
                timeout=timeout,
                max_attempts=max_attempts,
                sleep_fn=sleep_fn,
            )
            df = parse_tap_response(result_resp, output_format=output_format)
            elapsed = round(time.monotonic() - t0, 3)
            meta = {
                "endpoint": async_url,
                "mode": "async",
                "job_url": job_url,
                "adql_or_params": adql.strip(),
                "rows_returned": int(len(df)),
                "elapsed_s": elapsed,
            }
            df.attrs["tap_meta"] = meta
            return (df, meta) if return_meta else df
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            last_error = exc
            continue

    raise TapQueryError(f"All TAP async endpoints failed ({candidates}): {last_error}") from last_error


def query_chunked(
    adql_template: str,
    chunks: Iterable[dict[str, Any] | str],
    endpoint: str,
    *,
    fallback_endpoints: Iterable[str] = (),
    use_async: bool = False,
    output_format: str = "csv",
    timeout: float = DEFAULT_TAP_TIMEOUT_S,
    session: requests.Session | None = None,
    continue_on_chunk_error: bool = True,
    max_attempts: int = DEFAULT_MAX_RETRIES,
    sleep_fn: Callable[[float], None] = time.sleep,
    query_name_prefix: str = "chunk",
) -> ChunkedQueryResult:
    """Run an ADQL template over spatial/shell chunks and combine non-empty DataFrames."""
    frames: list[pd.DataFrame] = []
    queries: list[dict[str, Any]] = []
    errors: list[str] = []

    runner = run_tap_async if use_async else run_tap_sync

    for idx, chunk in enumerate(chunks):
        if isinstance(chunk, dict):
            adql = adql_template.format(**chunk)
            chunk_label = chunk.get("label", f"{query_name_prefix}_{idx}")
        else:
            adql = adql_template.format(chunk=chunk) if "{chunk}" in adql_template else str(chunk)
            chunk_label = f"{query_name_prefix}_{idx}"

        try:
            df, meta = runner(
                adql,
                endpoint,
                fallback_endpoints=fallback_endpoints,
                output_format=output_format,
                timeout=timeout,
                session=session,
                max_attempts=max_attempts,
                sleep_fn=sleep_fn,
                return_meta=True,
            )
            meta["name"] = str(chunk_label)
            queries.append(meta)
            if not df.empty:
                frames.append(df)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            err_msg = f"{chunk_label}: {exc}"
            errors.append(err_msg)
            if not continue_on_chunk_error:
                raise

    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return ChunkedQueryResult(df=combined, queries=queries, errors=errors)
