# Blender O3D IO Rework

**English** | [简体中文](README.zh-CN.md)

**Blender O3D IO Rework** is an enhanced, community-maintained fork of the
open-source `Blender-O3D-IO` / `OMSI O3D IO` importer and exporter for
**OMSI 2** models. It adds two feature groups missing from the public upstream
releases:

- **Automatic decryption** of encrypted (vertex-scrambled) O3D files.
- **Built-in DirectX text `.x` import** for models referenced by `model.cfg`,
  including materials and textures — no separate `io_import_x` add-on.

The import dialog option **Import .x files** remains visible and enabled by
default.

## Download

| Blender version | Package | How to install |
|---|---|---|
| **4.2 and newer** (4.3–4.5, 5.x) | [Blender-O3D-IO-Rework-1.1.0-extension.zip](dist/Blender-O3D-IO-Rework-1.1.0-extension.zip) | Preferences → Get Extensions → menu → Install from Disk |
| **4.1.x** | [Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip](dist/Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip) | Preferences → Add-ons → Install from Disk |
| **2.79b – 3.3.x** (legacy add-on) | [Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip](dist/Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip) | 2.79b: File → User Preferences → Add-ons → Install from File…; 3.x: Preferences → Add-ons → Install from Disk |

Install one package for the Blender version you are using. Do not enable two
OMSI importers at once. If you previously installed a development build named
`OMSI O3D IO (Import + Export)` or `Blender-O3D-IO-Public`, disable that old
add-on before enabling **Blender O3D IO Rework**.

**Current release: Blender O3D IO Rework 1.1.0.** Version numbering was
restarted for this unified project: all Blender builds share the same release
number (the earlier 5.3.1 modern and 1.1.8 legacy development labels are
retired). SHA-256 checksums are in [dist/SHA256SUMS.txt](dist/SHA256SUMS.txt).

## Features

### O3D vertex decryption

- Restores vertex positions, normals and UVs in encrypted O3D v4–v7 files.
- Covers both `key == 0` fixed-seed variants (flags bit 2 set or clear), non-zero
  keys and the alternative encryption seed.
- The crypto module also implements the inverse transform; the Blender 3.x
  exporter path (`export_o3d(..., encrypted=True)`) is wired to it.
- No private `o3d_crypto.py` is needed any more.

### DirectX `.x` import

- Reads OMSI's text DirectX format (`xof 0302txt 0032` / `xof 0303txt 0032`).
- Handles `Frame` hierarchy and `FrameTransformMatrix` transforms.
- Imports vertices, faces, per-corner normals, texture coordinates and material
  lists, including top-level named material references such as `{Material_1}`.
- Imports `SkinWeights` as vertex groups (no armature is generated).
- Uses the existing `model.cfg` material system, so `[matl]`, alpha, light maps
  and other material options apply to X meshes as well as O3D meshes.
- `.x` materials are double-sided; valid `MeshNormals` use smooth shading.

### Texture and parser fixes

- Texture lookup falls back to other OMSI image extensions with the same name.
  For example O405's `.x` files refer to `wheels.png`, while the shipped texture
  is `Texture/wheels.tga`; the correct texture is now found.
- Bone-list counts and bone names are parsed correctly for skinned O3D files
  (including `GN92_articul_bellows_*.o3d`).
- Extension checks are case-insensitive, so `.X` references are recognised.

### Inherited features

- OMSI `.o3d`, `.cfg`, `.sco` model import, `.map` tile import and O3D export
  (exporter included in the 1.1.0 modern package; original exporter from
  Blender-O3D-IO-Public in the 3.x package).
- LOD handling, material configuration and the existing OMSI material/shader
  integration from the upstream add-ons.

## Installation

### Blender 4.2 and newer

1. Download `dist/Blender-O3D-IO-Rework-1.1.0-extension.zip`.
2. Open **Edit → Preferences → Get Extensions**.
3. Open the dropdown in the top-right corner and choose **Install from Disk…**.
4. Select the ZIP as downloaded (do not unpack it), then enable
   **Blender O3D IO Rework**.

### Blender 4.1

1. Download `dist/Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip`.
2. Open **Edit → Preferences → Add-ons**.
3. Open the dropdown → **Install from Disk…**, select the ZIP, and enable
   **Blender O3D IO Rework**.

### Blender 2.79b – 3.3.x builds

1. Download `dist/Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip`.
2. For Blender 2.79b use **File → User Preferences → Add-ons → Install from File…**.
   For Blender 3.x use **Edit → Preferences → Add-ons → Install from Disk…**.
3. Enable **Blender O3D IO Rework**.

> After updating an already loaded add-on, **fully restart Blender** before
> importing again. Re-importing inside the same session keeps the old Python
> modules in memory.

## Usage

1. In Blender choose **File → Import → OMSI Model Config (*.cfg, *.sco, *.o3d)**.
2. Select a `model.cfg` (for example `MAN_NL_NG/Model/model_EN92.cfg` or
   `O405/Model/model_o405.cfg`).
3. Leave **Import .x files** enabled. The optional settings from the add-on
   (custom normals, hide additional LODs) work as before.
4. In Blender 4.x/5.x switch the viewport to **Material Preview** to see the
   textures. In Blender 2.79b use **Viewport Shading → Textured** or render with
   the classic **Blender Render** engine.

O3D decryption happens automatically when the file header contains an
encryption key. `.x` files referenced in `[mesh]` sections are imported without
any extra dialog options.

## Validation

This integration was tested against the standard OMSI 2 MAN NL/NG, Scania
Citywide GN14, O405 and Toyota Echosport model sets.

- **325 / 325** encrypted O3D files decrypted to vertices exactly equal to the
  reference decoder (float32); **0** mismatches or failures.
- All **1779** `.x` files under the installed OMSI `Vehicles` folder parse
  successfully; the only zero-vertex mesh is
  `OTOKAR_KENT_LF_V2_8K/Model/otokar/kokpit2.x`, whose `Mesh` block is empty.
- Re-encrypting `EN92_wagenkasten.o3d` with the integrated Blender 3.x exporter
  produced a **byte-identical** 242,508-byte file to the original game asset.
- Blender **2.79b** (fresh install from the legacy ZIP): full EN92
  `model_EN92.cfg` imported 210 meshes / 71454 vertices; the front door is
  visible and the diffuse textures render with the classic Blender Internal
  engine. Toyota imported 8/8 `.x` meshes (4924 extra vertices, 5426 extra
  faces) with textures; O405's 2/2 `.x` wheels resolved `wheels.tga` and
  `wheelf.tga`; Scania GN14 imported 41/41 `.x` textured meshes. O3D and cfg
  export also completed and the exported O3D parsed back successfully.
- Blender **3.3.21**: `Toyota_Echoverso/model/model.cfg` imported 8/8 `.x`
  meshes (4924 vertices, 5426 faces, 9 material slots); `Scania Citywide GN14`
  imported 41 `.x` and 233 O3D objects; `O405/model_o405.cfg` imported both
  `.x` wheels with `wheels.tga` and `wheelf.tga`.
- Blender **4.1.1**: EN92 decrypted and imported with bounds
  `(-1.275, -5.874, 0.194)` to `(1.275, 5.836, 2.989)`; Toyota 8/8 `.x`
  textured; O405 2/2 `.x` textured; Scania 41/41 `.x` textured. The legacy
  4.1 ZIP was also installed from disk in a clean Blender 4.1.1 profile.
- Blender **5.3.1** (installed extension): EN92 decrypted with the correct
  bounds; Toyota 8/8 `.x` textured; O405 2/2 `.x` textured; Scania 41/41 `.x`
  textured. A Blender 5.3 custom-normal crash on invalid O3D topology was fixed
  by validating the mesh before assigning normals. Since **1.0.1**, the
  full EN92 front-door transparency by keeping O3D face material indexes
  attached while invalid faces are removed; a diagnostic render confirms the
  door surfaces are visible again.
- Blender 4.2–5.2 were not individually runtime-tested; their package uses the
  same code path validated in Blender 4.1.1 and 5.3.1.

## Scope and known limitations

- The built-in `.x` reader supports **text** DirectX files only, not binary
  `.x` files. Every `.x` file in the tested OMSI 2 installation was text.
- Animations, `MeshVertexColors`, `DeclData` and similar extension blocks are
  skipped. `SkinWeights` become Blender vertex groups; no armature is created.
- `.x` import adds meshes and materials; this project does not add a `.x`
  exporter.
- Texture lookup searches the model's `texture` folder and parent folders. In
  the local installation, 1303 of 1312 texture references in referenced `.x`
  materials matched by basename; 9 references in three vehicles had no
  matching file at all and therefore remain untextured.
- Not an official upstream release. Keep the original author credits and
  license notices when redistributing.

## Credits and licenses

- **Blender-O3D-IO-Public** by Adam/Thomas Mathieson and contributors:
  <https://github.com/space928/Blender-O3D-IO-Public> (GPL-3.0; `dds_loader`
  component MIT).
- **OMSI O3D IO 5.3.0** combined importer/exporter port by Nathan Burnham
  (Road-hog123), Adam/Thomas Mathieson and the Blender 5.3 porter(s):
  importer GPL-3.0-only, exporter Apache-2.0. The 1.1.0 package includes those
  license files under `source/`.
- Thanks to the authors mentioned above for their dedicated development work
  and their magnificent spirit of open source; without their contributions,
  the OMSI modding community would not be as vibrant as it is today.
- O3D vertex-scramble behaviour was implemented from public OMSI loader /
  `omsi-o3d` reference behaviour; the crypto module is an independent Python
  implementation.
- openOMSI Project and its' `docs/FORMATS.md`：<https://github.com/openOMSI-org/openOMSI>

This repository contains components under more than one license. See
[LICENSE](LICENSE) (GPL-3.0), [LICENSE-APACHE-2.0.txt](LICENSE-APACHE-2.0.txt),
[LICENSE-MIT-dds_loader.txt](LICENSE-MIT-dds_loader.txt) and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). New integration code in this
repository is provided under GPL-3.0.

## Repository layout

```text
README.md / README.zh-CN.md   bilingual documentation
CHANGELOG.md                  version history
RELEASE_NOTES.md              suggested GitHub Release text
dist/                         ready-to-upload release assets and checksums
source/blender-4.1plus/     modern importer/exporter source (Blender 4.1+)
source/blender-3.x/           legacy add-on source (Blender 2.79–3.x)
```
