# Changelog

All Blender builds of **Blender O3D IO Rework** share one release number.

## 1.0.1 — Current release

### Fixed

- **EN92 front-door material assignment in Blender 4.1+/5.3**: O3D per-face
  material indexes are now assigned before `mesh.validate()` removes invalid
  polygons. Re-applying the original unfiltered list after validation shifted
  the material of every following face, which made the EN92 front door use
  transparent glass materials instead of its opaque door surfaces.
- Removed the post-validation `material_index = matl_ids[ind]` re-assignment
  from the modern importer.

### Packaging

- Rebuilt the extension, legacy-4.1 and legacy-3.x packages as `1.0.1`.
- Verified in Blender 5.3.1 and 4.1.1: EN92 front-door render restored, Toyota
  and O405 X materials still correct, Scania mixed O3D/X import still passes.

## 1.0.0 — Initial Rework build (test build)

The initial Rework build, distributed for testing. This unifies the modern
build (based on the OMSI O3D IO 5.3.0 importer/exporter ports) and the classic
Blender 3.x build (based on Blender-O3D-IO-Public 1.1.4) into a single project
line. The earlier development labels (`5.3.1` for the modern build and `1.1.8`
for the 3.x build) are retired.

### Added

- Bundled O3D vertex decryption/encryption module (`o3d_crypto.py`) supporting
  v4–v7 files, key-zero fixed seeds, the alternative seed and non-zero keys.
- Built-in DirectX text `.x` reader (`x_format.py`) and Blender mesh builder
  (`x_import.py`): frames, transforms, normals, UVs, material lists and named
  material references, plus skin weights as vertex groups.
- `model.cfg` material generation for `.x` meshes.
- Texture lookup fallback to other OMSI image extensions with the same stem
  (for example O405 `wheels.png` → shipped `wheels.tga`).

### Fixed

- `.x` meshes with mixed or inconsistent face orientation no longer lose
  faces: X-imported materials are double-sided.
- Valid `MeshNormals` now use smooth shading.
- Bone-list count and bone-name parsing for skinned O3D files.
- Case-insensitive `.x`/`.X` extension detection.
- Blender 4.1 compatibility when setting a `BLEND` material: fall back to
  `HASHED` where the 4.1 `shadow_method` enum does not support `BLEND`.
- Blender 5.3 compatibility: validate generated O3D mesh topology before
  assigning custom normals. Blender 5.3 crashed in the custom-normal setter
  when an OMSI O3D contained invalid/degenerate faces.
- Blender 3.x exporter: pass the vertex count (not the format version) to the
  encryption function.

### Packaging

- `Blender-O3D-IO-Rework-1.0.0-extension.zip` — Blender 4.2+ extension layout
  (manifest at archive root).
- `Blender-O3D-IO-Rework-1.0.0-legacy-4.1.zip` — Blender 4.1 legacy add-on
  layout (`blender_o3d_io_rework/` folder).
- `Blender-O3D-IO-Rework-1.0.0-legacy-3.x.zip` — Blender 3.x legacy add-on
  layout (`Blender-O3D-IO-Rework/` folder).

### Verified in this release

- Blender 3.3.21 (classic build): O3D decryption, X import, materials and
  texture fallback tests.
- Blender 4.1.1 (legacy package installed from the ZIP): EN92, Toyota
  Echosport, O405 and Scania Citywide GN14.
- Blender 5.3.1 (extension installed from the ZIP): EN92, Toyota Echosport,
  O405 and Scania Citywide GN14.
- 325/325 encrypted O3D files matched the reference decoder (float32 vertices);
  1779/1779 `.x` files in the local OMSI installation parsed successfully.

## Upstream baselines

- OMSI O3D IO 5.3.0 importer/exporter port
- Blender-O3D-IO-Public 1.1.4 source tree

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for credits and license
information.
