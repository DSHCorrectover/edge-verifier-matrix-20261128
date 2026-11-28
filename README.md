# edge-verifier-matrix-20261128

Cloud-edge Ed25519 verification matrix — first replay of the
verifier-divergence corpus (spec v1.1, DOI 10.5281/zenodo.24618874) against the
edge crypto stack family used by ESP32/ESP-IDF.

## Headline findings (three-tier failure taxonomy)
1. **divergent** — same signature, different verdicts across implementations (corpus, known)
2. **partial-accept-divergent** — python-cryptography accepts **6/11** small-order forgeries (cloud, measured)
3. **verifier-absent** — mbedTLS 3.6.2 core contains **no Ed25519 verifier at all**
   (EdDSA split out to TF-PSA-Crypto; zero implementation files in
   `library/`+`include/` by symbol-level check; PSA import of an Ed25519 key
   fails). A default ESP-IDF build cannot verify an Ed25519 receipt at any
   confidence level.

## Files
- `edge-verifier.c` — PSA-direct single-file verifier (no deps; compilable for ESP32)
- `vectors.json` — corpus spec v1.1 fixed vectors (hash-locked upstream)
- `REPORT-cloud-edge-signature-consistency.md` — full methodology + matrix
- `nightshift/` — first third-party record verdict (x402 #4127, commit-pinned)

## Reproduction
```
gcc -I<mbedtls-3.6.2>/include edge-verifier.c -L<mbedtls-3.6.2>/library -lmbedcrypto -o edge-verifier && ./edge-verifier
```
(Ed25519 requires TF-PSA-Crypto 1.x+ on the edge — which is itself the finding.)

— Guigui Wang, Correctover (AI Reliability) · draft-correctover-ccs rev10 (IETF)
