# DFT-STUDIO — Act II / Shot 2.2: Parseval

The renderer source is stored as a gzip+base64 archive so it can be restored exactly and checked against its SHA-256.

## Restore source

```powershell
python production/scripts/restore_compressed_source.py production/shots/act_ii_shot_2_2.py.gz.b64 --output production/shots/act_ii_shot_2_2.py --sha256 ee512801d048a1f63decc6a370df93375809931d43ca75d44059d906f9becdd7
```

## Render

From the repository root, with project dependencies and FFmpeg/FFprobe installed:

```powershell
python production/shots/act_ii_shot_2_2.py --workers 2
```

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
