# Conformance Listings — draft ledger (v0.3 §7 mechanism, live from day one)

Structure only, no numbers in paper. Each row: verifier pin + env + vector set + result + verification status of the row itself. Paid by the verified party; re-verified on each corpus release or implementation version change; stale declared, not aged silently. **The header exhibit (cross-SDK verdict divergence, major payment ecosystem, three official SDKs / three verdicts / one signature pair) goes here public-only after the disclosure window closes.**

| # | verifier (pin) | env | vector set | self-reported result | row verification status |
|---|---|---|---|---|---|
| 1 | **paymnts decision layer (APAF-1)**, `pym-main d8da214` | python 3.11, pyca cryptography 50.0.2 + `spec_crypto.check_ed25519_not_small_order` | verifier-divergence-corpus @ `cf47361`, vectors.json sha256 `0c517462…a04` | 11/11 small-order encodings rejected at key load (ingestion boundary); 4/11 forged signatures accepted by raw pyca 50.0.2 unreachable — key never loads; S=1/R=basepoint under identity key → `signature_invalid`; conformance tests T-SO-01..08 replay against live API+DB, no fixtures | 🔒 **citation lock: PASS** (independently recomputed by corpus maintainer 2026-11-28, API contents fetch @ cf47361, byte-identical) · 📋 **verdict column: self-reported, independent bench scheduled per cadence** · live evidence: browser-side verifier `/ui/verify` + `/.well-known/paymnts/example-bundle.json` (signature check, digest recompute, event-hash chain run client-side) · scope note recorded: degenerate keys unreachable ≠ every Ed25519 input safe (non-canonical S, key substitution, trust-chain = separate verdicts, matching corpus boundary) · source: AP2#402 comment 7241102563, maintainer response 7241167423 |

Notes:
- Listing 1 is the **first implementer-submitted row** — the mechanism produced its first real entry on publication day.
- Version-relative divergence datapoints on record: pyca 44.0.3 accepts 6/11 (corpus matrix) · pyca 50.0.2 accepts 4/11 (implementer row, version-pinned) — acceptance of degenerate inputs is a distribution across versions and policy variants, not a constant.
- "order < 2^126" threshold phrasing retired 2026-11-28: three independent parties landed on the subgroup/coset property test; §3.4 (v0.3) states the check as coset membership.
- Column-C vocabulary alignment: implementer's `small_order_ed25519_key` (ingestion) ↔ profile `forgery-key` (column C) — C names the cause, B fails closed at verify, core outcome column never rewritten.
