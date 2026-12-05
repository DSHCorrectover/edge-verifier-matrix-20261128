# AER-1 Signature-Bearing Receipt Profile — Sketch v0.3 (draft for open co-authoring)

**Authors (planned):** Guigui Wang (Correctover / ccs-verifier, research engine) · Brennan Zambo (Zambo / AER-1, commercial)
**Status:** third sketch; every point in this revision is a direct answer to the independent bench run of v0.2 (reviewer: Brennan Zambo, 2026-11-28, run before words, corrections included).
**Delta from v0.2 (2026-11-28):** see §8 Changelog. All new evidence is API-verified the same day it is cited.

**Parent threads:** AP2 #402 interop record (four-row v0.1 run, issuer-confirmed as-landed) · x402 #4127 measurement references (receipt pinned byte-identically at corpus commit `de36cfd`, comment-body SHA-256 `0672807f…617ee`)

---

## 1. Purpose (sharpened)

Define how a **signature-bearing AER-1 receipt** (schema 0.3+) is verified:
- any verifier can judge an AER-1 receipt without guessing schema semantics;
- "verified" means the same thing in every implementation (divergence is a defect, not an option);
- cross-schema inputs get a structured answer, never a silent one.

**Scope sentence (normative):** signature validity is not authorization validity. A `PASS` in this profile says the receipt's bytes are authentic and intact; it says nothing about whether the action described was authorized. The judgment of authorization lives above this profile.

## 2. Three-claim model + the fourth failure class (normative structure, clarified)

Verification results separate three independent claim columns. The columns do not collapse into each other: a verdict in one column is never reported as a verdict in another, and no threshold in one column fires independently of that column's own test.

| Claim column | Question answered | Failure vocabulary |
|---|---|---|
| **A. Schema applicability** (interop) | Is this receipt in scope of this verifier at all? | `NOT_APPLICABLE` (with `schema_detected`) — never pass/fail |
| **B. Signature validity** (cryptographic) | Does the signature verify over the carried canonical bytes under the carried key? | `PASS` / `FAIL` |
| **C. Key-property status** (implementation hygiene) | Is the carried key a non-vacuous, prime-order-coset key? | `ok` / `forgery-key` |

**Composition with AER-1 core outcomes (new):** the three columns compose with AER-1's five core outcome enumerations as follows — column A gates evaluation (out-of-scope → `NOT_APPLICABLE`, no B/C evaluation occurs); columns B and C are evaluated only for in-scope receipts and both MUST be reported (a receipt is fully acceptable only when B = `PASS` and C = `ok`; any other combination maps to the AER-1 outcome for rejected/unverifiable receipts, never to a silent accept).

Reference behavior (unchanged): ccs-verifier **1.7.0** (`npx ccs-verifier@1.7.0`) — schema gate → structured `NOT_APPLICABLE` (exit 0) for cross-schema input; B and C computed separately for in-scope receipts.

**Taxonomy** (measured, not hypothetical):

| class | meaning | measured anchor |
|---|---|---|
| divergent | same input, different verdicts across verifiers | corpus rows.json: 11 fixed vectors × 5 mainstream verifiers + policy variants |
| partial-accept-divergent | some mainstream verifiers accept forged inputs | pyca/cryptography 50.0.2 accepts 4/11 forgery vectors (two independent benches: Correctover + reviewer bench, AP2#402; pyca 44.0.3 = 6/11 retained as version-relative datapoint per LISTINGS.md) |
| verifier-absent | the consuming endpoint cannot verify at all | mbedTLS 3.6.2 core: zero Ed25519 verifier symbols at any configuration; PSA import of Ed25519 public key → `PSA_ERROR_INVALID_ARGUMENT` (reviewer bench 2026-11-28, measured on a factory-default build, with secp256r1 control import succeeding on the same build — the failure is Ed25519-specific) |

## 3. Verification semantics (updated — carried bytes only)

1. **Canonical bytes — Q1 closed per the v0.2 bench ruling**: the **only signature input is the producer-carried canonical bytes**. A re-derivation rule (RFC 8785 JCS over the record minus the signature/verification block) is a **producer-side construction rule and at most a consistency check**; a mismatch between carried and re-derived bytes is a `FAIL`, never a fallback; a receipt with no carried bytes is `NOT_APPLICABLE` to this profile — it is not "verified by re-derivation". Rationale (from the bench): a dual anchor giving a verifier two legitimate byte sources with no stated precedence reintroduces, at the canonicalization layer, the same divergence class this corpus documents — two verifiers, each conformant to the text, reaching different verdicts on the same receipt.
2. **x402 citation downgraded to what it proves**: the x402 ecosystem record (x402#4127 comment 7237482370) is a **re-derivation-only design** — its signature sits in a detached sig file whose only anchor is JCS re-derivation; it carries no producer-side canonical bytes. It is cited as: *a pinned re-derivation rule can reproduce across parties* (independently recomputed by the reviewer bench: sha256 of the JCS bytes minus the verification member = `5bf895e9f4f5f036d64eb1200ad2d57bad76b333fec3ec014420ce261c9cfb0c`, matching the sig file's `payload_sha256`). It is **not** cited as convergence on a dual rule — AER-1 is carried-bytes-only and Nightshift/x402 is re-derived-only: opposite single anchors, not two ecosystems converging.
3. **Output binding**: recomputed sha256 over the **carried** canonical bytes MUST equal `output_hash` (seam integrity — unchanged).
4. **Signature**: Ed25519 per RFC 8032, **strict** semantics — cofactorless verification over the 32-byte raw public key, as measured in the corpus matrix: noble **default** accepts 11/11 forgery vectors; noble under `zip215: false` accepts 0/11. The word "strict" in this profile means exactly the zip215-false behavior. No liberal-decode aliases.
5. **Key property (mandatory, column-separated)**: every carried key MUST pass a small-order/prime-order-coset check; a vacuous-cofactored forgery key makes column C report `forgery-key` and the receipt rejected regardless of the column B equation result. The order threshold does not fire independently of the coset test — it is the coset test's own parameter. *(Q2 unchanged: FAIL vs separate warning column, aligned with corpus poc-vacuity semantics. The 2^126 threshold phrasing is retired — three independent benches landed on the coset/subgroup property test, which §3.5 already states as the operative check; the threshold never fires independently of it.)*
6. **Verifier pin (normative, unchanged)**: every verification result MUST record `verifier: {impl, version}`. An unpinned "verified: true" is unauditable.

## 4. Deployment duties (pointer — moved out per Q5)

This profile defines what a verification result **means**. Duties imposed on a deployment (a different conformance subject with a different test) live in a **companion deployment profile** that references this one. If endpoint duties lived in the signature profile, every conformance claim for a plain verifier would inherit hardware obligations that do not apply to it, and "verifier-absent" — a property of an endpoint, not a verdict on a receipt — would blur the column separation §2 exists to protect.

One pointer sentence (normative): *a deployment that enforces receipt-authorized actions requires a verifier conformant to this profile.*

The §4 content of v0.2 (endpoint enforcement, mbedTLS 3.6.2 verifier-absent anchor with corrected error code, the 11-vector endpoint test — well-formed, moved verbatim) becomes the founding text of that companion deployment profile: AER-1 already scopes issuer authentication out of the core the same way (Section 13), and this split preserves that line.

## 5. Pinned vector base (day-one commitment, credited — status update)

- Correctover verifier-divergence corpus (DOI 10.5281/zenodo.24618874, spec v1.1): 11 small-order/zero-key forgery vectors — every conformant verifier MUST reject all 11; measured matrix: python-cryptography 50.0.2 4/11 accept (two independent benches; 44.0.3 = 6/11 version-relative per LISTINGS.md), noble default 11/11 accept / zip215-false 0/11, tweetnacl/Node-OpenSSL/openssl-cli per rows.json columns.
- Vectors are on the table **before** this profile's semantics are finalized (day-one plan, standing); credited to Correctover in every conformance listing.
- Third-party verification status (all on record, corpus `THIRD-PARTY-VERIFICATIONS.md` §1–4 @ `de36cfd`): AER-1 bench pass + independent spot-check matching the published matrix; AP2#402 two-party recomputation to manifest lock; x402 protocol-side receipt pinned byte-identically; v0.2 full bench with independent mbedTLS build and import test (2026-11-28, reviewer-confirmed).
- **Prior public disclosures of the same key-property flaw (context, credited):** Chainguard's Sigstore identity-point disclosure (chainguard.dev/unchained/no-not-rsa-2048); node-forge CVE-2026-125335 / GHSA-6889-vf6x-f3g5 (small-order keys accepted; fixed 1.4.3); sequoia-openpgp CVE-2026-115838; ecies/js #922 & ecies/rs #180; Mysten Labs, "Taming the many EdDSAs" (ePrint 2020/1244) + the ed25519-unsafe-libs list; Brendel–Cremers–Jackson–Zhao, "The Provable Security of Ed25519" (ePrint 2020/823). **The profile's contribution is the cross-implementation divergence measurement and data lock, not the attack class itself** — same fixed vectors, different verdicts across mainstream verifiers, is what no prior disclosure covers.

## 6. Open questions (co-authoring agenda, updated)

- ~~**Q1**~~ — **closed in v0.3 §3.1**: carried-bytes-only verification; re-derivation is a construction/consistency rule, mismatch = `FAIL`, no-carried-bytes = `NOT_APPLICABLE`. Adopted per the v0.2 bench ruling.
- **Q2** — key-property verdict vocabulary: `FAIL` vs. separate `warning` column (unchanged; column C separation now explicit in §2/§3.5).
- **Q3** — in-schema `verification` member vs. sidecar envelope (unchanged; note the x402 schema now carries an explicit verifier pin in-record, which tilts toward in-schema).
- **Q4** — conformance listing format and cadence: proposed answer from the commercial rail (2026-11-28, agreed by both sides): a listing is **re-verified on each corpus release and on any version change of the implementation under test**; a **stale listing says so** rather than silently aging; vectors and corpus stay open and free; what is paid for is the independent run, the evidence bundle, and the listing being maintained — **paid by the verified party, never by the schema author** (schema-author funding ends independence).
- **Q5** — **closed in v0.3 §4**: deployment duties move to a companion deployment profile referencing this one; the 11-vector endpoint test moves verbatim.
- **Q6 (new)** — determinism layer (v0.1 §3.5): removed in v0.2 silently, flagged in the bench; see changelog for the deliberate ruling, and whether the double-lock formula belongs in the companion deployment profile.

## 7. Conformance listing mechanism (new, structure only — the Dec 1 seat)

Listing = a record that a named verifier implementation, at a pinned version, rejected all 11 corpus vectors and implements §3 semantics, maintained by an independent verifier seat.

- **Who gets listed**: any implementation that passes a run under §3 semantics with the verifier pin recorded.
- **What a run costs the implementer**: paid by the implementer seeking the listing (structure only; numbers follow the artifact, per the standing arrangement — no numbers in paper).
- **What a stale listing looks like**: explicit `stale-as-of <corpus release>` marker; re-verification on each corpus release or implementation version change; a stale listing is declared, not aged silently.
- **Header exhibit (accepted by both sides)**: a major payment ecosystem's three official SDKs giving three different verdicts on the same signature pair (cross-SDK verdict divergence, reproduced on real runtimes; disclosure pending — this exhibit goes public sanitized, after the disclosure window closes).

## 8. Changelog

- v0.3.1 (2026-12-05): §5 adds prior-public-disclosure context (Sigstore/Chainguard, node-forge CVE-2026-125335, sequoia CVE-2026-115838, ecies #922/#180, Mysten ePrint 2020/1244, Brendel et al. ePrint 2020/823) — contribution framing hardened per honesty red-line; no semantic changes.
- v0.3 hot-patch (2026-11-28, second independent bench on AP2#402): §3.5 parenthetical rewritten — 2^126 threshold phrasing formally retired (redundant with the coset-test declaration in the same paragraph; flagged in the second bench). pyca 50.0.2 4/11 independently reproduced on the corpus vectors at cf47361 (matching the paymnts row); noble 2.4.0 default 11/11 / zip215-false 0/11 independently reproduced.
- v0.3 ledger sweep (2026-11-29, flagged by the reviewer bench): §2 verdict row and §5 matrix line updated from the retired pyca 44.0.3 6/11 figure to the two-bench-confirmed pyca 50.0.2 4/11 (matching the paymnts/APAF-1 row); 44.0.3 retained as a version-relative datapoint per LISTINGS.md. The §5 line had not moved with the hot-patch commit's changelog — this pass closes the divergence.
- v0.3 (2026-11-28): Q1 closed — carried-bytes-only verification per the v0.2 bench ruling (dual anchor withdrawn: two legitimate byte sources with no stated precedence reintroduce verifier divergence at the canonicalization layer; mismatch = FAIL never fallback; no carried bytes = NOT_APPLICABLE, never "verified by re-derivation"). x402 citation downgraded to re-derivation-only design, cited only for cross-party reproducibility of a pinned re-derivation rule — convergence claim withdrawn. mbedTLS 3.6.2 anchor corrected and strengthened: verifier absent at any configuration (zero Ed25519 symbols, no implementation file in library or include); import error code `PSA_ERROR_INVALID_ARGUMENT` (measured with secp256r1 control) replacing the hedged NOT_SUPPORTED. §4 split out per Q5 into a companion deployment profile; pointer sentence kept normative. §2 clarified: no column collapse, composition with AER-1 five core outcomes stated; scope sentence added ("signature validity is not authorization validity"). §3.4 strict semantics pinned: noble default 11/11 vs zip215-false 0/11, "strict" = zip215-false behavior. Key-property threshold declared non-independent of the coset test. Q4 answered with the commercial-rail consensus (paid by the verified party, re-verify per corpus release, stale declared). New §7 listing mechanism (structure only, no numbers) and the Dec 1 seat; cross-SDK divergence exhibit accepted as header exhibit post-disclosure. Determinism layer (v0.1 §3.5): its removal in v0.2 was **deliberate but unrecorded — now recorded**; the double-lock formula and its missing-prefix issue are deferred to the companion deployment profile (Q6) rather than silently dropped. Reference implementation fix: edge-verifier.c PSA key type 0x4101 → 0x4142 (PSA_KEY_TYPE_ECC_PUBLIC_KEY(PSA_ECC_FAMILY_TWISTED_EDWARDS); mbedTLS 3.6.2 defines no ED25519_PUBLIC_KEY macro); measured verdicts unchanged.
- v0.2 (2026-11-28): dual-anchor canonicalization proposal (Q1) with x402 cross-ecosystem evidence; verifier pin made normative (§3.5); new §4 endpoint-enforcement clause with measured verifier-absent anchor; taxonomy table (divergent / partial-accept-divergent / verifier-absent); ccs-verifier reference updated 1.7 → 1.7.0 (structured NOT_APPLICABLE now released); third-party verification status updated (x402 receipt + AER-1 four-row issuer confirmation, same day).
- v0.1 (2026-11-28): first sketch — three-claim model, RFC 8032 strict semantics, day-one vector base, Q1–Q4.

---
Guigui Wang — 2026-11-28. Per the standing arrangement: run first, words after. The reviewer's bench runs are credited in-line; send v0.4 findings the same way.
