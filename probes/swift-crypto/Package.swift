// swift-tools-version:6.0
import PackageDescription

let package = Package(
    name: "SmallOrderProbe",
    dependencies: [
        // pinned 3.15.1: dep manifest tools-version (5.10) must be <= root tools-version
        .package(url: "https://github.com/apple/swift-crypto.git", exact: "3.15.1")
    ],
    targets: [
        .executableTarget(
            name: "Probe",
            dependencies: [.product(name: "Crypto", package: "swift-crypto")]
        )
    ]
)
