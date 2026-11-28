# AER-1 Signature-Bearing Receipt Profile — Sketch v0.2 (draft for open co-authoring)

**Authors (planned):** Guigui Wang (Correctover / ccs-verifier, research engine) · Brennan Zambo (Zambo / AER-1, commercial)
**Status:** second sketch, same division of labor; built in the open, both names on the work.
**Delta from v0.1 (2026-11-28):** see §7 Changelog. All new evidence is API-verified the same day it is cited.

**Parent threads:** AP2 #402 interop record (four-row v0.1 run, issuer-confirmed as-landed) · x402 #4127 measurement references (receipt pinned byte-identically at corpus commit `de36cfd`, comment-body SHA-256 `0672807f…617ee`)

---

## 1. Purpose (unchanged from v0.1, sharpened)

Define how a **signature-bearing AER-1 receipt** (schema 0.3+) is verified — and, new in v0.2, what it means for the **consuming endpoint** to be capable of verifying at all:
- any verifier can judge an AER-1 receipt without guessing schema semantics;
- "verified" means the same thing in every implementation (divergence is a defect, not an option);
- cross-schema inputs get a structured answer, never a silent one;
- **an endpoint that enforces receipt-authorized actions must possess a verifier** — "verified" must be a representable state where the action lands.

## 2. Three-claim model + the fourth failure class (normative structure, updated)

Verification results separate three independent claim columns (unchanged):

| Claim column | Question answered | Failure vocabulary |
|---|---|---|
| **A. Schema applicability** (interop) | Is this receipt in scope of this verifier at all? | `NOT_APPLICABLE` (with `schema_detected`) — never pass/fail |
| **B. Signature validity** (cryptographic) | Does the signature verify over the canonical bytes under the carried key? | `PASS` / `FAIL` |
| **C. Key-property status** (implementation hygiene) | Is the carried key a non-vacuous, prime-order-coset key? | `ok` / `forgery-key` |

Reference behavior (updated, released): ccs-verifier **1.7.0** (`npx ccs-verifier@1.7.0`) — schema gate → structured `NOT_APPLICABLE` (exit 0) for cross-schema input; B and C computed separately for in-scope receipts. The AER-1 receipt from the 2026-11-28 interop run now returns structured NOT_APPLICABLE (previously a TypeError — the honest-ERROR row that motivated the gate).

**New taxonomy these columns support** (measured, not hypothetical):

| class | meaning | measured anchor |
|---|---|---|
| divergent | same input, different verdicts across verifiers | corpus rows.json: 11 fixed vectors × 5 mainstream verifiers + policy variants |
| partial-accept-divergent | some mainstream verifiers accept forged inputs | pyca/cryptography 44.0.3 accepts 6/11 forgery vectors |
| verifier-absent | the consuming endpoint cannot verify at all | mbedTLS 3.6.2 core: zero Ed25519 verifier; PSA import of Ed25519 public key → NOT_SUPPORTED |

## 3. Verification semantics (proposed, updated)

1. **Canonical bytes** — v0.2 proposes a **dual anchor**, resolving Q1: producer-carried `canonical_bytes` remains the primary signature input (trust the seam, per the Nightshift dayscan row [1] pattern); where a re-derivation rule is needed, it MUST be RFC 8785 JCS over the record minus the signature/verification block. The x402 ecosystem measurement record (x402#4127 comment 7237482370) independently uses exactly this JCS-minus-verification-block construction — two ecosystems converging on the same rule is the profile's cross-check.
2. **Output binding**: recomputed sha256 over canonical bytes MUST equal `output_hash` (seam integrity — unchanged).
3. **Signature**: Ed25519 per RFC 8032, strict cofactorless verification over the 32-byte raw public key. No liberal-decode aliases (unchanged).
4. **Key property (mandatory)**: every carried key MUST pass a small-order/prime-order-coset check; a vacuous-cofactored forgery key makes verification `FAIL` regardless of the equation result. *(Q2 unchanged — FAIL for order < 2^126, aligned with corpus poc-vacuity semantics.)*
5. **Verifier pin (new, normative)**: every verification result MUST record `verifier: {impl, version}`. The corpus shows verdicts depend on implementation and policy variant; an unpinned "verified: true" is unauditable. The x402 measurement schema adopted this field the same day — the pin is becoming ecosystem-common practice, this profile just makes it normative.

## 4. Endpoint enforcement requirement (new in v0.2 — the verifier-absent clause)

A deployment that enforces receipt-authorized actions at an endpoint MUST have an Ed25519 verifier compiled in and MUST be testable against the pinned vector base. Concretely:
- embedded stacks split EdDSA out of the default core (mbedTLS 3.6.2 measured: `grep -rli ed25519 library include` → 0 implementation files; `psa_import_key(ED25519_PUBLIC_KEY)` → NOT_SUPPORTED) — such a build is **non-conformant** for receipt-enforcing endpoints even though it is a factory default;
- the test is cheap and deterministic: run the corpus's 11 fixed vectors on the endpoint's own verifier; conformance = all 11 rejected, results appended to the shared matrix;
- artifacts and rebuild recipe: DOI 10.5281/zenodo.24625354; repo DSHCorrectover/edge-verifier-matrix-20261128 @ `29e5f375` (SHA-256SUMS in-repo); edge verifier reference implementation `edge-verifier.c` (single file, PSA direct, no external deps).

Rationale: a cloud-signed agent instruction (payment → unlock → actuate) that arrives at a verifier-absent endpoint has no representable "verified" state — the failure is silent by construction, which is worse than divergence.

## 5. Pinned vector base (day-one commitment, credited — status update)

- Correctover verifier-divergence corpus (DOI 10.5281/zenodo.24618874, spec v1.1): 11 small-order/zero-key forgery vectors — every conformant verifier MUST reject all 11; measured matrix: python-cryptography 6/11 accept, noble 11/11 accept (published), tweetnacl/Node-OpenSSL/openssl-cli per rows.json columns.
- Vectors are on the table **before** this profile's semantics are finalized (day-one plan, standing); credited to Correctover in every conformance listing.
- Third-party verification status (all on record, corpus `THIRD-PARTY-VERIFICATIONS.md` §1–4 @ `de36cfd`): AER-1 bench pass + independent spot-check matching the published matrix; AP2#402 two-party recomputation to manifest lock; x402 protocol-side receipt pinned byte-identically.

## 6. Open questions (co-authoring agenda, updated)

- **Q1** — *answered in v0.2 §3.1 by proposal*: dual anchor (carried bytes primary, JCS-minus-verification-block as the re-derivation rule); confirm or override.
- **Q2** — key-property verdict vocabulary: `FAIL` vs. separate `warning` column (unchanged).
- **Q3** — in-schema `verification` member vs. sidecar envelope (unchanged; note the x402 schema now carries an explicit verifier pin in-record, which tilts toward in-schema).
- **Q4** — conformance listing format and cadence (unchanged).
- **Q5 (new)** — does the endpoint-enforcement clause (§4) belong in this profile or in a separate deployment-profile document?

## 7. Changelog

- v0.2 (2026-11-28): dual-anchor canonicalization proposal (Q1) with x402 cross-ecosystem evidence; verifier pin made normative (§3.5); new §4 endpoint-enforcement clause with measured verifier-absent anchor; taxonomy table (divergent / partial-accept-divergent / verifier-absent); ccs-verifier reference updated 1.7 → 1.7.0 (structured NOT_APPLICABLE now released); third-party verification status updated (x402 receipt + AER-1 four-row issuer confirmation, same day).
- v0.1 (2026-11-28): first sketch — three-claim model, RFC 8032 strict semantics, day-one vector base, Q1–Q4.

---
Guigui Wang — 2026-11-28. Per the standing arrangement: run first, words after.
