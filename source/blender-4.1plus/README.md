# Blender O3D IO Rework 1.0.1 — modern build (Blender 4.1+)

This is the modern source package of **Blender O3D IO Rework**:

- Blender **4.2+**: install the extension ZIP (`Get Extensions → Install from Disk`).
- Blender **4.1**: install the legacy-format ZIP (`Add-ons → Install from Disk`).
- The package contains both the importer and exporter, based on the OMSI O3D IO
  5.3.0 ports by Adam/Thomas Mathieson, Nathan Burnham (Road-hog123) and
  contributors.

Rework adds O3D vertex decryption, a built-in DirectX text `.x` importer with
model.cfg material integration, texture extension fallback, double-sided X
materials, smooth normals, bone parsing fixes, and compatibility with Blender
4.1 through 5.3.

License files remain at `importer/LICENSE` (GPL-3.0-only),
`exporter/LICENSE.txt` (Apache-2.0), and
`importer/o3d_io/dds_loader/LICENSE` (MIT). See the project's top-level
README, THIRD_PARTY_NOTICES and CHANGELOG in the release repository for full
documentation and credits.

After updating code or enabling the add-on for the first time, restart Blender
or enable it from Preferences before importing a model.
