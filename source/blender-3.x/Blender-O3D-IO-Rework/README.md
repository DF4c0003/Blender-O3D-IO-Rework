# Blender O3D IO Rework 1.1.0 — Blender 2.79–3.x build

This is the legacy Blender 2.79–3.x source package of **Blender O3D IO Rework**,
derived from the classic `Blender-O3D-IO-Public` add-on by Adam/Thomas
Mathieson and contributors.

Blender 3.x: install the ZIP through `Edit → Preferences → Add-ons → Install from Disk…`.
Blender 2.79b: use `File → User Preferences → Add-ons → Install from File…`.
Then enable **Blender O3D IO Rework**.

Features in this build:

- O3D vertex decryption/encryption for v4–v7 encrypted O3D files;
- built-in DirectX text `.x` importer with model.cfg material integration;
- O405-style texture extension fallback (`wheels.png` → `wheels.tga`);
- double-sided `.x` materials, smooth normals and skin weights as vertex groups;
- bone parsing fixes for skinned O3D files.
- Blender 2.79b compatibility: Python 3.5 syntax, legacy scene/group object
  linking, classic texture-slot materials, D3D/alpha texture handling, and
  cfg import/export fallbacks. Tested with Blender 2.79b and 3.3.21.

The original GPL-3.0 LICENSE, `o3d_io/dds_loader/LICENSE` (MIT) and the
upstream French README (`README-FR.md`) are preserved. For the complete
English/Chinese documentation, credits and changelog see the release
repository README.md, README.zh-CN.md, THIRD_PARTY_NOTICES.md and CHANGELOG.md.
