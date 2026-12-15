// Extract evenly spaced JPEG frames from each video.
// usage: swift extract_frames.swift <videos_dir> <out_dir> <frames_per_second>
import AVFoundation
import AppKit

let args = CommandLine.arguments
let inDir = URL(fileURLWithPath: args[1])
let outDir = URL(fileURLWithPath: args[2])
let fps = Double(args.count > 3 ? args[3] : "3") ?? 3
try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)

let files = try FileManager.default.contentsOfDirectory(at: inDir, includingPropertiesForKeys: nil)
    .filter { $0.pathExtension.lowercased() == "mp4" }
    .sorted { $0.lastPathComponent < $1.lastPathComponent }

let sema = DispatchSemaphore(value: 0)
Task {
    for (vi, f) in files.enumerated() {
        let asset = AVURLAsset(url: f)
        let dur = try await asset.load(.duration).seconds
        let gen = AVAssetImageGenerator(asset: asset)
        gen.appliesPreferredTrackTransform = true
        gen.requestedTimeToleranceBefore = .zero
        gen.requestedTimeToleranceAfter = .zero
        var t = 0.0, n = 0
        while t < dur {
            let (cg, _) = try await gen.image(at: CMTime(seconds: t, preferredTimescale: 600))
            let rep = NSBitmapImageRep(cgImage: cg)
            let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.95])!
            let name = String(format: "v%02d_f%04d.jpg", vi, n)
            try data.write(to: outDir.appendingPathComponent(name))
            t += 1.0 / fps; n += 1
        }
        print("video \(vi) \(f.lastPathComponent): \(String(format: "%.1f", dur))s -> \(n) frames")
    }
    sema.signal()
}
func rep_w(_ cg: CGImage) -> String { "\(cg.width)x\(cg.height)" }
sema.wait()
