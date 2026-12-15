// Convert a USDZ to OBJ via ModelIO. usage: swift usdz_to_obj.swift in.usdz out.obj
import ModelIO
let a = CommandLine.arguments
let asset = MDLAsset(url: URL(fileURLWithPath: a[1]))
try asset.export(to: URL(fileURLWithPath: a[2]))
print("exported \(asset.count) top-level objects")
