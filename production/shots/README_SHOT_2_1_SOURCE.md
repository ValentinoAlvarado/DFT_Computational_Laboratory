# Shot II/2.1 renderer source recovery

The exact renderer source is archived as gzip+base64 text at:

- `production/shots/act_ii_shot_2_1.py.gz.b64`

Restore the runnable Python file from repository root:

```powershell
python production/scripts/restore_compressed_source.py production/shots/act_ii_shot_2_1.py.gz.b64 --output production/shots/act_ii_shot_2_1.py
```

Expected restored source SHA-256:

`f4913474755a239cc3ced9732233ec330fb8af8b749f9b89aa7316547bfbe92c`

The downloadable shot package also includes the uncompressed renderer and all assets/QA files.
