# Independent timestamp for the Astro-Hunter research notes

[Raidh Shaaz Waleed](https://orcid.org/0009-0003-8360-7835) · Version 1.0

[FreeTSA](https://freetsa.org/index_en.php) issued an [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161.html)
timestamp on **16 December 2026 at 06:56:12.606 UTC**. The response serial
number is `0x0AD65935`. The timestamp request used a SHA-512 digest of
[SHA256SUMS](SHA256SUMS) and a random nonce. The manifest contains SHA-256
digests for 23 files, including the [target note](../target/README.md), the
[matched pilot](README.md), the code, results and [version record](RECORD.md).
The latter also commits to the two retained archive digests.

This receipt supports the existence of the matching material by the timestamp.
It cannot establish who first conceived the work, prove scientific novelty or
validate an astrophysical interpretation. The service received only a cryptographic
imprint of the research files. The GitHub publication followed the
timestamp. No external preregistration is implied.

## Independent verification

Use the exact commit, preserving the original file bytes. From
`swarm_variables/reviews/gaia_visit_screen`, use OpenSSL and a POSIX shell
with `sha256sum`. Obtain the trust anchor directly from the timestamp authority.
Check its SHA-256 certificate fingerprint independently. At issuance it was
`A6:37:9E:7C:EC:C0:5F:AA:3C:BF:07:60:13:D7:45:E3:27:BB:BA:A3:8C:0B:9A:F2:24:69:D4:70:1D:18:AA:BC`.

```sh
sha256sum -c pilot/SHA256SUMS
work=$(mktemp -d)
openssl base64 -d -in pilot/public.tsr.b64 -out "$work/public.tsr"
openssl base64 -d -in pilot/public.tsq.b64 -out "$work/public.tsq"
curl -fsSL https://freetsa.org/files/cacert.pem -o "$work/ca.pem"
openssl x509 -in "$work/ca.pem" -noout -fingerprint -sha256
openssl ts -verify -data pilot/SHA256SUMS -in "$work/public.tsr" -CAfile "$work/ca.pem"
openssl ts -verify -queryfile "$work/public.tsq" -in "$work/public.tsr" -CAfile "$work/ca.pem"
openssl ts -reply -in "$work/public.tsr" -text
```

Both verification commands should report `Verification: OK`. The receipt,
request and these instructions were added after the manifest was formed.
The signature covers the time and message imprint. These instructions are
outside its scope.
