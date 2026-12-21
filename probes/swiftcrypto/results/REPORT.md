# swift-crypto probe result — 2026-12-21

- Implementation: apple/swift-crypto 3.15.1 (BoringSSL backend, Linux/server-side Swift)
- Run: actions run 50792698484, job 156746674384 (ubuntu-24.04, Swift 6.0.1)
- Vectors: ccs-conformance-vectors `vectors/ed25519-small-order-divergence-v0.1` (manifest SHA-256 identity-accept 155ca1e6... / order2-reject c3d39618...)
- Method: Curve25519.Signing.PublicKey(rawRepresentation:) + isValidSignature
- Root cause of earlier probe failures (for the record): package root directory named
  `probes/swift-crypto` made SwiftPM derive the root package identity from the directory
  name, colliding with dependency identity `swift-crypto` -> cyclic / product-not-found.
  Renamed to `probes/swiftcrypto`. Fixed by renaming only; no SwiftPM config changes.

## Verdict

| vector | swift-crypto 3.15.1 | tweetnacl 1.4.0 | pyca | forge accepted? |
|---|---|---|---|---|
| identity-accept | **ACCEPT** | ACCEPT | ACCEPT | yes — zero-secret forged signature verifies |
| order2-reject | REJECT | REJECT | REJECT | no |

**Apple swift-crypto joins the ACCEPT camp**: a signature forged without any secret key
verifies against a small-order (identity) public key on the Linux/server-side Swift stack.
Consumer-level surface: server-side Swift applications using swift-crypto for receipt /
authorization signature verification.
