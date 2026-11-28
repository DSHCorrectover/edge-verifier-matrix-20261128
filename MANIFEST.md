# Evidence bundle: cloud-edge Ed25519 verification matrix (2026-11-28)
Contents:
- edge-verifier.c (PSA-direct single-file verifier, compilable for ESP32 via TF-PSA-Crypto)
- vectors.json (corpus spec v1.1 fixed vectors, hash-locked upstream DOI 10.5281/zenodo.24618874)
- REBUILD-RECIPE.sh (verbatim build/config mutation recipe — the methodology IS the evidence)
- REPORT-cloud-edge-signature-consistency.md (three-tier failure taxonomy)
Key results:
- python-cryptography: 6/11 small-order forgeries ACCEPTED
- mbedTLS 3.6.2 core: zero Ed25519 verifier (EdDSA split to TF-PSA-Crypto; symbol-level check)
Repo: github.com/DSHCorrectover/edge-verifier-matrix-20261128 (main=7ecacd6 (v0.3 hot-patch + LISTINGS row 1), refreshed 2026-11-28 after Brennan v0.2 review)
