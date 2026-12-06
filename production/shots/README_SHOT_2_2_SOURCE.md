# II/2.2 renderer source recovery

Restore and verify the renderer from the repository root:

```powershell
python production/scripts/restore_compressed_source.py production/shots/act_ii_shot_2_2.py.gz.b64 --output production/shots/act_ii_shot_2_2.py --sha256 ee512801d048a1f63decc6a370df93375809931d43ca75d44059d906f9becdd7
```

The checksum refers to the uncompressed Python source. The MP4 workprint is generated separately; the archive is not a rendered deliverable.
