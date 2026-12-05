# DFT-STUDIO V3 — instalar el entorno de render

El repositorio fija Manim como extra `cinema` y el lock actual resuelve Manim Community 0.22.1. Ambos instaladores reutilizan el `.venv` existente; no clonan el repositorio ni crean otro entorno.

## Windows / PowerShell

Desde la raíz del repositorio, con la terminal de PyCharm apuntando al `.venv` existente:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\cinema\install_v3_render_environment.ps1
```

Para añadir Blender si no está instalado:

```powershell
.\scripts\cinema\install_v3_render_environment.ps1 -InstallBlender
```

El script instala/valida FFmpeg y MiKTeX/dvisvgm si faltan, sincroniza `uv.lock` con los extras `dev` y `cinema` (o usa pip en el entorno activo), ejecuta `manim checkhealth`, Ruff, pytest, el validador científico y el render V3 nativo 1920×1080/60 fps.

## Debian / Ubuntu

Con el entorno `.venv` existente activado o presente en la raíz del repositorio:

```bash
bash scripts/cinema/install_v3_render_environment.sh
```

Instala dependencias del sistema para Cairo/Pango, FFmpeg y LaTeX/dvisvgm; luego sincroniza el lock y ejecuta las mismas verificaciones y el render.

Los dos scripts abortan si no detectan un entorno virtual existente. No crean ni reemplazan el entorno del proyecto.