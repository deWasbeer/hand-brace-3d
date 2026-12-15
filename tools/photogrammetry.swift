// Run Apple's Object Capture (RealityKit PhotogrammetrySession) on a folder of images.
// usage: swift photogrammetry.swift <images_dir> <out.usdz> [preview|reduced|medium|full|raw]
import Foundation
import RealityKit

let args = CommandLine.arguments
let inDir = URL(fileURLWithPath: args[1], isDirectory: true)
let outURL = URL(fileURLWithPath: args[2])
let detailArg = args.count > 3 ? args[3] : "medium"
let detail: PhotogrammetrySession.Request.Detail = [
    "preview": .preview, "reduced": .reduced, "medium": .medium, "full": .full, "raw": .raw,
][detailArg] ?? .medium

guard PhotogrammetrySession.isSupported else { print("Object Capture not supported on this Mac"); exit(1) }

var cfg = PhotogrammetrySession.Configuration()
cfg.sampleOrdering = .sequential
cfg.featureSensitivity = .high
cfg.isObjectMaskingEnabled = true

let session = try PhotogrammetrySession(input: inDir, configuration: cfg)
let done = DispatchSemaphore(value: 0)
Task {
    for try await out in session.outputs {
        switch out {
        case .requestProgress(_, let f): print(String(format: "progress %.0f%%", f * 100)); fflush(stdout)
        case .requestComplete(_, let r): print("complete: \(r)")
        case .requestError(_, let e): print("ERROR: \(e)")
        case .invalidSample(let id, let reason): print("invalid sample \(id): \(reason)")
        case .skippedSample(let id): print("skipped sample \(id)")
        case .processingComplete: print("processing complete"); done.signal()
        case .processingCancelled: print("cancelled"); done.signal()
        default: break
        }
    }
}
try session.process(requests: [.modelFile(url: outURL, detail: detail)])
done.wait()
