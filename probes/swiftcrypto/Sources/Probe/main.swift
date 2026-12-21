import Foundation
import Crypto

// Pinned vectors: DSHCorrectover/ccs-conformance-vectors vectors/ed25519-small-order-divergence-v0.1
// Zero-secret forged signature (S = (2^250 + 1234567890) mod l, R = S*B).

func hx(_ s: String) -> [UInt8] {
    var b: [UInt8] = []
    var i = 0
    let a = Array(s)
    while i < a.count {
        b.append(UInt8(String(a[i]) + String(a[i+1]), radix: 16)!)
        i += 2
    }
    return b
}

let sig = hx("436eb5eb6be7dff60249decd6528d7e27dbb244cc9f6a8efb3acebe8c84e3163d202964900000000000000000000000000000000000000000000000000000004")
let msg = Data("arbitrary receipt forged without any secret".utf8)
let vectors: [(String, String, String, String)] = [
    ("identity-accept", "0100000000000000000000000000000000000000000000000000000000000000", "ACCEPT", "tweetnacl-1.4.0=ACCEPT, pyca=ACCEPT"),
    ("order2-reject", "ecffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f", "REJECT", "tweetnacl-1.4.0=REJECT, pyca=REJECT")
]

var results: [String] = []
for (name, pkHex, expect, known) in vectors {
    var verdict = "REJECT"
    var initError = ""
    do {
        let pk = try Curve25519.Signing.PublicKey(rawRepresentation: Data(hx(pkHex)))
        verdict = pk.isValidSignature(Data(sig), for: msg) ? "ACCEPT" : "REJECT"
    } catch {
        initError = String(describing: error).replacingOccurrences(of: "\"", with: "'")
        verdict = "REJECT-AT-KEY-INIT"
    }
    let divergence = verdict == expect ? "NO" : "YES"
    let obj = "{\"vector\":\"\(name)\",\"swift-crypto\":\"\(verdict)\",\"init_error\":\"\(initError)\",\"divergence_from_known\":\"\(divergence)\",\"known\":\"\(known)\"}"
    results.append(obj)
    print(obj)
}
try? ("[" + results.joined(separator: ",\n") + "]").write(to: URL(fileURLWithPath: "swift-crypto-results.json"), atomically: true, encoding: .utf8)
