# Fuentes maestras DFT-STUDIO V4.4

El archivo canónico que debe versionarse aquí es:

`DFT-STUDIO_Guion_Definitivo_v4_4.pdf`

Especificación verificada del archivo recibido:
- 24 páginas A4 (612 × 792 pt).
- 320,307 bytes.
- SHA-256: `3c2b9e041f731d75b263da60e393e6f7f85ed6134dc1b0e3093093097c1b490d`.

Para incorporar exactamente el original desde una copia local, colócalo en la raíz del repositorio y ejecuta:

```powershell
.\production\scripts\add_v4_4_source_pdf.ps1
```

El script verifica tamaño, firma PDF y SHA-256 antes de copiarlo a esta carpeta, crear un commit y hacer push a la rama `production/dft-studio-v4-4-render-audit`.

**Importante:** hasta que el script se ejecute y el PDF aparezca en GitHub, esta carpeta contiene solo este registro; no debe afirmarse que el binario ya está versionado.
