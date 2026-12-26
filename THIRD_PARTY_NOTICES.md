# Third-party notices and licenses

This repository is an unofficial enhancement build. It contains or derives
from the following projects and components.

## Blender-O3D-IO-Public

- Authors: Adam / Thomas Mathieson and contributors
- Source: <https://github.com/space928/Blender-O3D-IO-Public>
- License: GNU GPL-3.0 (see `source/blender-3.x/Blender-O3D-IO-Rework/LICENSE`)
- Bundled `dds_loader` component: MIT license, copyright (c) 2015 Edoardo
  Dominici (see the `LICENSE` in `dds_loader/`).
- The Blender 3.x package is based on this project's classic add-on tree and
  keeps its original headers, contribution notices and license files.

## OMSI O3D IO 5.3.0 (combined modern importer + exporter)

- Importer: GPL-3.0-only; based on the Blender-O3D-IO importer lineage by
  Adam/Thomas Mathieson and contributors (5.3.x import-only port).
- Exporter: Apache License 2.0; Nathan Burnham (Road-hog123), originally
  ported from blender-omsi-exporter 3.2.1-rc.0.
- Modern port maintainers per the upstream manifest: Nathan Burnham
  (Road-hog123), Adam/Thomas Mathieson, and the Blender 5.3 porter(s).
- Original license files are preserved in the source tree:
  `source/blender-4.1plus/importer/LICENSE`,
  `source/blender-4.1plus/exporter/LICENSE.txt`, and
  `source/blender-4.1plus/importer/o3d_io/dds_loader/LICENSE`.

## O3D vertex scrambling/decryption implementation

The `o3d_crypto.py` module is an independent pure-Python implementation of the
vertex scramble used by the OMSI 2 O3D loader and described by public
openOMSI / Rust `omsi-o3d` reference behaviour. It does not copy the withheld
private `o3d_crypto.py` from upstream.

## Integration changes

The `.x` importer, crypto integration, texture fallback and compatibility
changes in this repository are provided under the GNU GPL-3.0 (GPL-3.0-only
in the modern Blender 4.1+ package; the 3.x fork files retain their original
GPL-3.0-or-later SPDX headers).

## License texts

- [LICENSE](LICENSE) — GPL-3.0 (from the 5.3.x importer)
- [LICENSE-APACHE-2.0.txt](LICENSE-APACHE-2.0.txt) — Apache-2.0 (exporter)
- [LICENSE-MIT-dds_loader.txt](LICENSE-MIT-dds_loader.txt) — MIT (dds_loader)

These licenses cover only their respective components. Refer to each
component's source headers and bundled license files for the exact terms.
