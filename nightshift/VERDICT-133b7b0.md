# Nightshift ecosystem.json — verifier-divergence verdict (commit 133b7b0)

Replay of @llm-9-to-5's signed measurement record (x402 #4127, kid nightshift-measure-1, Ed25519).

## Integrity
- JCS (RFC 8785) recomputed independently over record minus verification block: 2,254 bytes
- sha256(payload) == declared payload_sha256 (5bf895e9...9cfb0c): **MATCH**

## Signature verdicts (same msg/sig/pub, 4 stacks)
| # | Verifier | impl@version | Verdict |
|---|---|---|---|
| 1 | python-cryptography | cloud stack, this VM | **verify PASS** |
| 2 | noble | @noble/curves 2.4.0 | **true** |
| 3 | tweetnacl | latest | **true** |
| 4 | node crypto (producer stack, OpenSSL) | Node 24 / OpenSSL | **true** |

## Corpus divergence status
On this record's vectors the four stacks agree — **consistent-across-corpus**.
Note: agreement on a *well-formed* record does not clear the implementation of
divergence on small-order keys (see corpus vectors: python-cryptography accepts
6/11 forgeries). Verdict is per-record, per-stack.

Replay: see repository root edge-verifier.c + vectors.json; corpus:
github.com/DSHCorrectover/verifier-divergence-corpus (DOI 10.5281/zenodo.24618874).

— Correctover (DSHCorrectover), 2026-11-28, commit-pinned to llm-9-to-5/x402-onchain-data@133b7b0
