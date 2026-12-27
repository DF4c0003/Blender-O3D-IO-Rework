# Suggested GitHub Release

**Tag:** `v1.1.0`  
**Title:** `Blender O3D IO Rework 1.1.0`  
**Repository:** `DF4c0003/Blender-O3D-IO-Rework` (suggested)

```markdown
# Blender O3D IO Rework 1.1.0

A community rework of the open-source Blender-O3D-IO / OMSI O3D IO importer
and exporter. Encrypted O3D meshes are decrypted automatically, and DirectX
text `.x` models referenced by `model.cfg` are imported with materials and
textures. No external crypto module or `io_import_x` add-on is required.

## Assets

- `Blender-O3D-IO-Rework-1.1.0-extension.zip` — **Blender 4.2+** (Get Extensions → Install from Disk)
- `Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip` — **Blender 4.1.x** (Add-ons → Install from Disk)
- `Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip` — **Blender 2.79b – 3.3.x** (Blender 2.79b: File → User Preferences → Add-ons → Install from File…)
- `SHA256SUMS.txt` — SHA-256 checksums

## Highlights

- O3D v4–v7 vertex decryption: key-zero seeds, non-zero keys, alternative seed.
- Built-in text `.x` importer: Frame transforms, MeshNormals, UVs, material
  lists and `{Material_1}` references, SkinWeights as vertex groups.
- model.cfg materials on `.x` meshes, texture extension fallback
  (`wheels.png` → `wheels.tga`), double-sided X materials and smooth normals.
- Skinned O3D bone parsing fixes and case-insensitive `.x`/`.X` detection.
- Blender 4.1 material enum compatibility and Blender 5.3 custom-normal
  compatibility.
- **Blender 2.79b support**: Python 3.5, classic texture-slot materials,
  legacy scene/group linking, DDS/TGA texture handling and cfg import/export
  fallbacks.
- Includes the 1.0.1 fix for EN92 full-model front-door transparency
  (preserving O3D per-face material indexes across mesh validation).
- Version numbering is unified as Rework 1.1.0 for all Blender builds.

## Validation

- 325/325 encrypted O3D files matched the reference decoder (float32 vertices).
- All 1779 `.x` files in the tested OMSI installation parsed successfully.
- Runtime tests passed in **Blender 2.79b**, **Blender 3.3.21**,
  **Blender 4.1.1** and **Blender 5.3.1**: EN92 O3D decryption, Toyota Echosport X materials, O405
  X wheels with texture fallback, and Scania Citywide GN14 mixed O3D/X import.
- Blender 2.79b also passed EN92 front-door render, Toyota 8/8, O405 2/2 and
  Scania 41/41 textured `.x` checks, plus O3D/cfg export and re-parse.
- Blender 4.2–5.2 were not individually tested; they use the same modern code
  path as 4.1.1 and 5.3.1.

完全退出并重新启动 Blender 后再导入；安装后请在偏好设置中启用
**Blender O3D IO Rework**。

README: [English](README.md) · [简体中文](README.zh-CN.md)
```

Attach these files from `dist/` to the GitHub Release:

1. `Blender-O3D-IO-Rework-1.1.0-extension.zip`
2. `Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip`
3. `Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip`
4. `SHA256SUMS.txt`
