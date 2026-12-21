// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "SmallOrderProbe",
    dependencies: [
        // NOTE: package root dir must NOT be named "swift-crypto" - SwiftPM derives
        // root identity from the directory name, which collides with apple/swift-crypto
        .package(url: "https://github.com/apple/swift-crypto.git", exact: "3.15.1")
    ],
    targets: [
        .executableTarget(
            name: "Probe",
            dependencies: [.product(name: "Crypto", package: "swift-crypto")]
        )
    ]
)
