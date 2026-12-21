// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "SmallOrderProbe",
    dependencies: [
        // Pinned: 3.15.1 manifest is tools-version 5.x compatible; latest (5.4.0) requires tools 6.2
        .package(url: "https://github.com/apple/swift-crypto.git", exact: "3.15.1")
    ],
    targets: [
        .executableTarget(
            name: "Probe",
            dependencies: [.product(name: "Crypto", package: "swift-crypto")]
        )
    ]
)
