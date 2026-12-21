// swift-tools-version:6.0
import PackageDescription

let package = Package(
    name: "SmallOrderProbe",
    dependencies: [
        .package(url: "https://github.com/apple/swift-crypto.git", from: "3.0.0")
    ],
    targets: [
        .executableTarget(
            name: "Probe",
            dependencies: [.product(name: "Crypto", package: "swift-crypto")],
            swiftSettings: [.swiftLanguageMode(.v5)]
        )
    ]
)
