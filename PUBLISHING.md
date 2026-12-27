# GitHub publishing checklist

This folder is the ready-to-publish **Blender O3D IO Rework 1.1.0** repository
bundle. It has **not** been uploaded to GitHub yet. The copy in the workspace
is an initialized Git repository with an initial commit on `main`, tag
`v1.1.0`, and no remote. The ZIP archive contains the same files without the
`.git` directory.

## Suggested repository

- Owner: `DF4c0003`
- Name: `Blender-O3D-IO-Rework`
- Description: `Blender O3D IO Rework — OMSI O3D decryption, built-in DirectX X import, CFG/SCO/MAP support`
- Suggested topics: `omsi`, `omsi2`, `blender`, `o3d`, `blender-addon`, `modding`
- Default branch: `main`

## Publish from a terminal

```powershell
cd github_release_Blender-O3D-IO-Rework-1.1.0
git remote add origin https://github.com/DF4c0003/Blender-O3D-IO-Rework.git
git push -u origin main
git push origin v1.1.0
```

Then create a GitHub Release from tag `v1.1.0`. Use the text in
`RELEASE_NOTES.md` and attach the files in `dist/`.

If starting from the ZIP archive instead, extract it, run `git init -b main`,
`git add -A` and commit, then add the remote and push `main`; create and push
tag `v1.1.0` separately.

If the repository name is changed, update the URL above.

## Before clicking Publish

- [ ] Confirm the target repository name and visibility (public recommended).
- [ ] Check that no machine-specific paths, credentials or game files were
      committed. This bundle contains only code, docs, ZIPs and checksums.
- [ ] Confirm the license/credits in `THIRD_PARTY_NOTICES.md` are acceptable.
- [ ] Optionally repeat a smoke test on Blender 4.2–5.2 if available.
      Blender 2.79b, 3.3.21, 4.1.1 and 5.3.1 have been tested.
- [ ] Attach the three ZIP files and `SHA256SUMS.txt` to the Release.

## Release metadata

- Tag: `v1.1.0`
- Title: `Blender O3D IO Rework 1.1.0`
- Assets: `dist/Blender-O3D-IO-Rework-1.1.0-extension.zip`,
  `dist/Blender-O3D-IO-Rework-1.1.0-legacy-4.1.zip`,
  `dist/Blender-O3D-IO-Rework-1.1.0-legacy-2.79-3.x.zip`,
  `dist/SHA256SUMS.txt`
