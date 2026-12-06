# DFT-STUDIO — Act II / Shot 2.2: Parseval

The renderer source is stored as a gzip+base64 archive so it can be restored exactly and checked against its SHA-256.

## Restore source

```powershell
python production/scripts/restore_compressed_source.py production/shots/act_ii_shot_2_2.py.gz.b64 --output production/shots/act_ii_shot_2_2.py --sha256 ee512801d048a1f63decc6a370df93375809931d43ca75d44059d906f9becdd7
```

## Render on Windows PowerShell

Use the committed runner from the repository root. It reuses .venv\\Scripts\\python.exe when present, checks NumPy/Pillow/pytest and FFmpeg/FFprobe, restores the source by SHA-256, runs the Parseval tests and renders the workprint. It does not create or replace a virtual environment.

```powershell
.\\production\\scripts\\run_parseval_shot.ps1 -Workers 2
```

For a clean chunk rerender, add `-NoResume`.

The default command prepares and caches deterministic numerical arrays, renders fourteen independently validated 48-frame chunks, resumes only valid outputs within the renderer fingerprint directory, assembles the MP4, adds the continuous procedural score, validates the complete decode, generates a contact sheet and creates a ZIP delivery package.

To render one chunk only:

```powershell
python production/shots/act_ii_shot_2_2.py --chunk-index 0
```

To assemble already rendered chunks:

```powershell
python production/shots/act_ii_shot_2_2.py --assemble
```

This source has been implemented and syntax-checked. The MP4 workprint remains pending until render and visual/media QA gates are executed.


## Actual Windows render

- 14/14 chunks rendered, two workers, 33.05 s.
- 672 frames, 1920×1080, 24 fps, H.264, 28 s.
- FFprobe, full decode and ZIP integrity passed.
- MP4 SHA-256: c28cf7e26e7cfddf8883669b07ff4f437bf54f1a96d496461faf71a92d625e39.
- ZIP SHA-256: cddb4d662ff96874134cc3c699859f11ddc52a8b186cc1a5d46b5fd79595babd.
- Contact sheet generated at qa/shot_2_2/ACT_II_SHOT_2_2_ebfd48c07506_CONTACT_SHEET.jpg; SHA-256 4f9a8dc8c6196b9db98bfc34f5988775f7d0feb4a18c035172bba485b18a3c9.
- Visual review still required. Upload the contact sheet before marking the shot approved.
