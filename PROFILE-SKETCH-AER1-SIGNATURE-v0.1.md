# AER-1 Signature-Bearing Receipt Profile — Sketch v0.1 (draft for open co-authoring)

**Authors (planned):** Guigui Wang (Correctover / ccs-verifier, research engine) · Brennan Zambo (Zambo / AER-1, commercial)
**Status:** first sketch, per the agreed division — Correctover research engine, Zambo commercial; built in the open, both names on the work.
**Parent threads:** AP2 #402 interop record · x402 #4127 measurement references · llm-9-to-5/x402-onchain-data evidence records

---

## 1. Purpose

Define how a **signature-bearing AER-1 receipt** (schema 0.3+) is verified, so that:
- any verifier can judge an AER-1 receipt without guessing schema semantics;
- "verified" means the same thing in every implementation (divergence is a defect, not an option);
- cross-schema inputs get a structured answer, never a silent one.

## 2. Three-claim model (normative structure)

Every verification result MUST separate three independent claims into separate columns:

| Claim column | Question answered | Failure vocabulary |
|---|---|---|
| **A. Schema applicability** (interop) | Is this receipt in scope of this verifier at all? | `NOT_APPLICABLE` (with `schema_detected`) — never pass/fail |
| **B. Signature validity** (cryptographic) | Does the signature verify over the canonical bytes under the carried key? | `PASS` / `FAIL` |
| **C. Key-property status** (implementation hygiene) | Is the carried key a non-vacuous, prime-order-coset key (small-order/cofactored forgery excluded)? | `ok` / `forgery-key` |

A verifier that collapses B and C into one boolean, or that reports A as an exception, is non-conformant.
Reference behavior: ccs-verifier 1.7.0 (`npx ccs-verifier@1.7.0`) — schema gate → structured `NOT_APPLICABLE` (exit 0) for cross-schema input; B and C computed separately for in-scope receipts.

## 3. Verification semantics (proposed, for open review)

1. **Canonical bytes**: the receipt's `canonical_bytes` (as carried) is the signature input. If a producer re-serializes, the profile requires RFC 8785 JCS over the record minus the signature/verification block — one canonicalization, not verifier-specific re-derivations. *(open question Q1: JCS vs. producer-carried bytes — both, or carried-only?)*
2. **Output binding**: recomputed sha256 over canonical bytes MUST equal `output_hash` (seam integrity — the Nightshift dayscan pattern, row [1] of the 2026-11-28 interop run).
3. **Signature**: Ed25519 per RFC 8032, strict cofactorless verification over the 32-byte raw public key. No liberal-decode aliases.
4. **Key property (mandatory, not optional)**: every carried key MUST pass a small-order/prime-order-coset check before the signature claim is even evaluated. A vacuous-cofactored forgery key makes the whole verification `FAIL` regardless of the equation result. *(Q2: FAIL vs. separate warning column — we propose FAIL for keys of order < 2^126, aligned with corpus poc-vacuity semantics.)*
5. **Determinism layer (optional but creditable)**: receipts MAY carry `meta_verification` — judge diversity ≥ 2 independent implementations, claim double-lock (`sha256(claim_text)[:16] == claim_digest`), idempotent replay digest, minimal dependency surface. ccs-verifier 1.7 gates these when declared.

## 4. Pinned vector base (day-one commitment, credited)

The profile's conformance vectors come from the **Correctover verifier-divergence corpus** (DOI 10.5281/zenodo.24618874, spec v1.1):
- 11 small-order/zero-key forgery vectors (order-1/2/4/8 + non-canonical variants) — every conformant verifier MUST reject all 11 (a verifier accepting any is non-conformant; python-cryptography currently accepts 6/11, noble accepts 11/11 — measured, published);
- cloud-edge extension: mbedTLS 3.6.2 / ESP-IDF stack `verifier-absent` status documented (github.com/DSHCorrectover/edge-verifier-matrix-20261128, SHA-256 pinned);
- vectors are on the table **before** this profile's semantics are finalized, per the day-one plan; credited to Correctover in every conformance listing.

## 5. Open questions (co-authoring agenda)

- **Q1** — canonicalization: producer-carried `canonical_bytes` (trust the seam) vs. mandatory JCS re-derivation (trust the rule)?
- **Q2** — key-property verdict vocabulary: `FAIL` vs. separate `warning` column?
- **Q3** — does AER-1 want a `verification` member in future schema versions (making ccs-verifier directly applicable), or a sidecar verification envelope (keeping NOT_APPLICABLE as the correct interop verdict)?
- **Q4** — conformance listing format: who publishes the verified-matrix, and at what cadence?

## 6. Next step

Zambo + Correctover iterate this sketch in the open. Once semantics land, the same artifacts get re-run under 1.7+ and rows append to the AP2 interop record next to the original four.

— 2026-11-28, sketch by Guigui Wang; to be co-branded on adoption.
