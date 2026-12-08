"""Synthetic FITS, JPEG, TAP response, cutout, and TESS light-curve fixtures."""

from __future__ import annotations

import io
import json
import tarfile
from typing import Any

from astropy.io import fits
import numpy as np
from PIL import Image
import requests


def make_mock_response(
    status_code: int = 200,
    *,
    text: str = "",
    content: bytes | None = None,
    headers: dict[str, str] | None = None,
    url: str = "https://example.invalid/tap/sync",
) -> requests.Response:
    """Build a real requests.Response object without any network I/O."""
    resp = requests.Response()
    resp.status_code = status_code
    resp.url = url
    if headers:
        resp.headers.update(headers)
    if content is not None:
        resp._content = content
    else:
        resp._content = text.encode("utf-8")
    resp.encoding = "utf-8"
    return resp


def make_json_response(
    payload: Any,
    status_code: int = 200,
    *,
    headers: dict[str, str] | None = None,
    url: str = "https://example.invalid/api",
) -> requests.Response:
    """Build a JSON requests.Response object."""
    merged_headers = {"Content-Type": "application/json"}
    if headers:
        merged_headers.update(headers)
    return make_mock_response(
        status_code=status_code,
        text=json.dumps(payload),
        headers=merged_headers,
        url=url,
    )


def make_fits_bytes(
    data: np.ndarray,
    header_cards: dict[str, Any] | None = None,
) -> bytes:
    """Serialize a numpy array + optional header cards into FITS bytes."""
    hdu = fits.PrimaryHDU(np.asarray(data, dtype=np.float32))
    if header_cards:
        for key, val in header_cards.items():
            hdu.header[key] = val
    buf = io.BytesIO()
    hdu.writeto(buf, overwrite=True)
    return buf.getvalue()


def make_tar_gz_unwise_bytes(
    w1_data: np.ndarray,
    w2_data: np.ndarray,
) -> bytes:
    """Create a .tar.gz archive mimicking unWISE cutout_fits output."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for band, arr in (("w1", w1_data), ("w2", w2_data)):
            fits_bytes = make_fits_bytes(arr, {"BAND": band.upper()})
            info = tarfile.TarInfo(name=f"unwise-0000p000-{band}-img-m.fits")
            info.size = len(fits_bytes)
            tf.addfile(info, io.BytesIO(fits_bytes))
    return buf.getvalue()


def make_jpeg_bytes(rgb: np.ndarray | None = None, size: int = 64) -> bytes:
    """Create JPEG image bytes for cutout fetcher tests."""
    if rgb is None:
        arr = np.zeros((size, size, 3), dtype=np.uint8)
        arr[..., 1] = 128
    else:
        arr = np.asarray(rgb, dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr, mode="RGB").save(buf, format="JPEG")
    return buf.getvalue()


def make_point_source_image(
    size: int = 97,
    pixscale_arcsec: float = 0.262,
    fwhm_arcsec: float = 1.3,
    peak: float = 800.0,
    sky: float = 10.0,
    noise_sigma: float = 1.0,
    seed: int = 42,
) -> np.ndarray:
    """Generate a clean synthetic 2D cutout containing a single centered Gaussian star."""
    rng = np.random.default_rng(seed)
    cy, cx = (size - 1) / 2.0, (size - 1) / 2.0
    yy, xx = np.indices((size, size), dtype=float)
    sigma_px = (fwhm_arcsec / 2.35482) / pixscale_arcsec
    r2 = (xx - cx) ** 2 + (yy - cy) ** 2
    img = sky + noise_sigma * rng.normal(size=(size, size))
    img += peak * np.exp(-0.5 * r2 / (sigma_px ** 2))
    return img


def add_gaussian_source(
    img: np.ndarray,
    dx_arcsec: float,
    dy_arcsec: float,
    pixscale_arcsec: float = 0.262,
    fwhm_arcsec: float = 1.3,
    peak: float = 400.0,
) -> np.ndarray:
    """Return a copy of img with an added Gaussian source at (dx_arcsec, dy_arcsec)."""
    out = np.array(img, dtype=float, copy=True)
    h, w = out.shape
    cx = (w - 1) / 2.0 + dx_arcsec / pixscale_arcsec
    cy = (h - 1) / 2.0 + dy_arcsec / pixscale_arcsec
    yy, xx = np.indices((h, w), dtype=float)
    sigma_px = (fwhm_arcsec / 2.35482) / pixscale_arcsec
    out += peak * np.exp(-0.5 * ((xx - cx) ** 2 + (yy - cy) ** 2) / (sigma_px ** 2))
    return out


def inject_diffraction_spikes(
    img: np.ndarray,
    pixscale_arcsec: float = 0.262,
    amplitude: float = 250.0,
    diagonal: bool = False,
) -> np.ndarray:
    """Inject prominent diffraction spikes extending beyond 4 arcsec."""
    out = np.array(img, dtype=float, copy=True)
    h, w = out.shape
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    yy, xx = np.indices((h, w), dtype=float)
    dx_arcsec = (xx - cx) * pixscale_arcsec
    dy_arcsec = (yy - cy) * pixscale_arcsec
    r_arcsec = np.hypot(dx_arcsec, dy_arcsec)

    if diagonal:
        d1 = np.abs(dx_arcsec - dy_arcsec) / np.sqrt(2.0)
        d2 = np.abs(dx_arcsec + dy_arcsec) / np.sqrt(2.0)
        mask = (r_arcsec > 3.5) & ((d1 <= 0.45) | (d2 <= 0.45))
    else:
        mask = (r_arcsec > 3.5) & ((np.abs(dx_arcsec) <= 0.45) | (np.abs(dy_arcsec) <= 0.45))
    out[mask] += amplitude
    return out


def inject_saturation(
    img: np.ndarray,
    *,
    nan_core: bool = False,
    flat_top_value: float = 65535.0,
) -> np.ndarray:
    """Inject either a flat-topped saturated peak (>=4 contiguous pixels) or NaN bleed."""
    out = np.array(img, dtype=float, copy=True)
    h, w = out.shape
    cy, cx = h // 2, w // 2
    if nan_core:
        out[cy - 6 : cy + 7, cx - 6 : cx + 7] = np.nan
    else:
        out[cy - 2 : cy + 2, cx - 2 : cx + 2] = flat_top_value
    return out


def make_einstein_ring_cutout(
    size: int = 96,
    pixscale_arcsec: float = 0.262,
    *,
    include_arcs: bool = True,
    uniform_halo: bool = False,
    noise_sigma: float = 0.01,
    seed: int = 123,
) -> dict[str, np.ndarray]:
    """Build synthetic (3, H, W) grz science and ls-dr10-resid cutouts.

    Bands order: 0=g, 1=r, 2=z.
    """
    rng = np.random.default_rng(seed)
    cy, cx = (size - 1) / 2.0, (size - 1) / 2.0
    yy, xx = np.indices((size, size), dtype=float)
    dx_arcsec = (xx - cx) * pixscale_arcsec
    dy_arcsec = (yy - cy) * pixscale_arcsec
    r_arcsec = np.hypot(dx_arcsec, dy_arcsec)
    theta = np.arctan2(dy_arcsec, dx_arcsec)

    # Red ETG deflector core (brighter in r and z than g)
    core_profile = np.exp(-r_arcsec / 0.85)
    core_g = 2.0 * core_profile
    core_r = 6.0 * core_profile
    core_z = 11.0 * core_profile

    resid_g = noise_sigma * rng.normal(size=(size, size))
    resid_r = noise_sigma * rng.normal(size=(size, size))
    resid_z = noise_sigma * rng.normal(size=(size, size))

    if include_arcs:
        # Three discrete blue tangential lensed arcs/counter-images around r ~ 2.3"
        arc_angles_rad = [np.deg2rad(25.0), np.deg2rad(110.0), np.deg2rad(-135.0)]
        arc_amps = [0.65, 0.55, 0.45]
        for ang, amp in zip(arc_angles_rad, arc_amps):
            dtheta = np.arctan2(np.sin(theta - ang), np.cos(theta - ang))
            radial_term = np.exp(-0.5 * ((r_arcsec - 2.3) / 0.35) ** 2)
            az_term = np.exp(-0.5 * (dtheta / 0.28) ** 2)
            arc = amp * radial_term * az_term
            resid_g += arc
            resid_r += 0.38 * arc
            resid_z += 0.14 * arc
    elif uniform_halo:
        # Smooth radially symmetric seeing/spiral halo (should fail clump contrast & tangentiality)
        halo = 0.25 * np.exp(-0.5 * ((r_arcsec - 2.3) / 0.7) ** 2)
        resid_g += halo
        resid_r += 0.20 * halo
        resid_z += 0.10 * halo

    sci_g = core_g + resid_g
    sci_r = core_r + resid_r
    sci_z = core_z + resid_z

    return {
        "science_grz": np.stack([sci_g, sci_r, sci_z], axis=0),
        "resid_grz": np.stack([resid_g, resid_r, resid_z], axis=0),
        "pixscale": pixscale_arcsec,
    }


def make_tess_lightcurve(
    *,
    duration_days: float = 27.0,
    cadence_minutes: float = 2.0,
    dip_times: tuple[float, ...] = (12.5,),
    dip_duration_days: float = 0.04,
    dip_depth: float = 0.05,
    noise_sigma: float = 0.0015,
    bkg_spike_at_dip: bool = False,
    centroid_shift_at_dip_px: float = 0.0,
    sap_depth_scale: float = 1.0,
    seed: int = 7,
) -> dict[str, np.ndarray]:
    """Build deterministic synthetic TESS light-curve arrays."""
    rng = np.random.default_rng(seed)
    dt = cadence_minutes / (24.0 * 60.0)
    time_d = np.arange(1500.0, 1500.0 + duration_days, dt)
    n = len(time_d)

    pdcsap = 1.0 + noise_sigma * rng.normal(size=n)
    sap = 1.0 + noise_sigma * rng.normal(size=n)
    sap_bkg = 100.0 + 1.5 * rng.normal(size=n)
    mom_centr1 = 500.0 + 0.01 * rng.normal(size=n) + 0.002 * (time_d - 1500.0)
    mom_centr2 = 500.0 + 0.01 * rng.normal(size=n) - 0.001 * (time_d - 1500.0)
    quality = np.zeros(n, dtype=int)

    for t0 in dip_times:
        in_dip = np.abs(time_d - t0) <= 0.5 * dip_duration_days
        pdcsap[in_dip] -= dip_depth
        sap[in_dip] -= dip_depth * sap_depth_scale
        if bkg_spike_at_dip:
            sap_bkg[in_dip] += 40.0
        if centroid_shift_at_dip_px != 0.0:
            mom_centr1[in_dip] += centroid_shift_at_dip_px

    return {
        "time": time_d,
        "pdcsap_flux": pdcsap,
        "sap_flux": sap,
        "sap_bkg": sap_bkg,
        "mom_centr1": mom_centr1,
        "mom_centr2": mom_centr2,
        "quality": quality,
    }
