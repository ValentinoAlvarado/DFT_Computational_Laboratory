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
