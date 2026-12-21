import Foundation
import Crypto

// Pinned vectors: DSHCorrectover/ccs-conformance-vectors vectors/ed25519-small-order-divergence-v0.1
// manifest SHA-256 identity-accept 155ca1e6... / order2-reject c3d39618...
// Zero-secret forged signature (S = (2^250 + 1234567890) mod l, R = S*B).

func hx(_ s: String) -> [UInt8] {
    var b: [UInt8] = []
    var i = 0
    while i < s.count {
        let a = Array(s)
        let byte = String(a[i]) + String(a[i+1])
        b.append(UInt8(byte, radix: 16)!)
        i += 2
    }
    return b
}

struct Vec {
    let name: String
    let pkHex: String
    let known: [String: String]
}

let sig = hx("436eb5eb6be7dff60249decd6528d7e27dbb244cc9f6a8efb3acebe8c84e3163d202964900000000000000000000000000000000000000000000000000000004")
let msg = Data("arbitrary receipt forged without any secret".utf8)
let vectors: [Vec] = [
    Vec(name: "identity-accept", pkHex: "0100000000000000000000000000000000000000000000000000000000000000", known: ["tweetnacl-1.4.0": "ACCEPT", "pyca-cryptography": "ACCEPT"]),
    Vec(name: "order2-reject",   pkHex: "ecffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f", known: ["tweetnacl-1.4.0": "REJECT", "pyca-cryptography": "REJECT"])
]

var results: [String] = []
for v in vectors {
    var verdict = "REJECT"
    var initError = ""
    do {
        let pk = try Curve25519.Signing.PublicKey(rawRepresentation: Data(hx(v.pkHex)))
        let ok = pk.isValidSignature(Data(sig), for: msg)
        verdict = ok ? "ACCEPT" : "REJECT"
    } catch {
        initError = String(describing: error).replacingOccurrences(of: "\"", with: "'")
        verdict = "REJECT-AT-KEY-INIT"
    }
    let obj = "{\"vector\":\"\(v.name)\",\"swift-crypto\":\"\(verdict)\",\"init_error\":\"\(initError)\",\"known\":{\"tweetnacl-1.4.0\":\"\(v.known["tweetnacl-1.4.0"]!)\",\"pyca-cryptography\":\"\(v.known["pyca-cryptography"]!)\"}}"
    results.append(obj)
    print(obj)
}
try? ("[" + results.joined(separator: ",\n") + "]").write(to: URL(fileURLWithPath: "swift-crypto-results.json"), atomically: true, encoding: .utf8)
