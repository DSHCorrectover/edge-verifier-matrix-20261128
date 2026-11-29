# AER-1 Conformance Listing Mechanism — One-Pager

**Status**: structure only, no numbers (per the standing arrangement: terms follow the artifact; pricing set separately by the seat operator).
**Base text**: PROFILE-SKETCH-AER1-SIGNATURE-v0.3.md @ `0f6c9a5` (edge-verifier-matrix-20261128, main) — the agreed base for the Dec 1 review.
**Living ledger**: LISTINGS.md (same repo, main) — the mechanism went live on publication day with its first implementer-submitted row.

## 1. What a listing is

A conformance listing is a record — maintained by the independent verifier seat (Correctover) — that a named verifier implementation, at a pinned version, satisfies §3 semantics on the pinned corpus (verifier-divergence-corpus, DOI 10.5281/zenodo.24618874, manifest-locked).

A listing row carries, in this order:

1. **verifier pin** — name + version + relevant configuration + runtime (§1: a name without version does not identify a path; a version without its relevant configuration does not either).
2. **environment** — language runtime, crypto backend, OS context as recorded.
3. **vector set** — corpus id + commit + content hashes (vectors / rows / manifest), pinned so any reader can re-run.
4. **self-reported result** — the implementer's own verdict, labeled as such.
5. **row verification status** — what the seat actually verified about the row itself (citation lock, independent recompute) vs what remains self-reported (verdict column, bench scheduled per cadence). The two are never fused.

## 2. Verification-status tiers (declared, not implied)

- 🔒 **citation lock** — the seat independently recomputed every cited artifact at the pinned commit; byte-identical.
- 📋 **verdict: self-reported, bench scheduled** — the implementer's numbers stand as submitted until the seat's independent bench lands; the row says so in plain text.
- **stale** — a listing past its re-verification point carries `stale-as-of <corpus release>`; a stale listing is declared, not aged silently.

## 3. Who pays what (structure only — numbers follow the artifact)

| Party | Pays for | Gets |
|---|---|---|
| Implementer seeking a listing | listing verification fee (independent run + evidence pack + listing maintenance) | the listing row, verified-status tiers, re-verification per release |
| Enterprise / audit side | audit verification fee (independent re-verification of a listed implementation against the pinned corpus) | evidence pack a stranger can replay |
| Everyone | **nothing** | the corpus itself — vectors, rows, manifest, DOI — open and free |

**Cadence**: re-verification on each corpus release or implementation version change; no silent aging.

## 4. The seat and the boundaries

- **Seat operator**: Correctover (AI Reliability) — independent of the implementations it lists; the corpus maintainer (github.com/DSHCorrectover/verifier-divergence-corpus) and the listing seat are the same independence boundary as the profile's own attribution discipline: instruments name their scope; an instrument does not certify its own result.
- **What a listing does not claim**: a verified listing says the implementation behaved as recorded on the pinned vectors at the pinned version. It does not certify "every Ed25519 input safe" — degenerate-key reachability is one verdict; non-canonical S, key substitution, and trust-chain checks are separate verdicts (the §5 scope note carries the same boundary).
- **Terms follow the artifact**: the mechanism existed first (v0.3 §7, published), the ledger filled the same day (LISTINGS.md row 1), commercial terms attach to the working artifact — no paper before product.

## 5. Header exhibit (status)

Cross-SDK verdict divergence in a major payment ecosystem's three official SDKs — one signature pair, three verdicts on real runtimes (the divergence class the whole mechanism exists to catch).

**Status**: disclosure window open. The coordinated-disclosure thread is live; the designated platform channel (AntSRC) is the submission route. This exhibit goes on the listing page public-only, sanitized, after the disclosure window closes — as agreed on both sides. Until then the row space is reserved, and the mechanism runs on implementer rows.

## 6. Day-one proof

The mechanism was published as structure (v0.3 §7) and produced its first real implementer-submitted row (LISTINGS.md row 1) on publication day, with the row's own verification status honestly tiered (citation lock independently recomputed by the corpus maintainer; verdict column self-reported, bench scheduled). The seat exists on paper before Dec 1 — which was the point of the exercise.

---
*Guigui Wang, Correctover (AI Reliability) · corpus: github.com/DSHCorrectover/verifier-divergence-corpus @ de36cfd · profile: PROFILE-SKETCH-AER1-SIGNATURE-v0.3 @ 0f6c9a5 · ledger: LISTINGS.md @ 0f6c9a5*
