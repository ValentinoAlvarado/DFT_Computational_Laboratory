# DFT-STUDIO V3 — informe real de instalación del entorno

**Fecha:** 2026-12-05  
**Entorno inspeccionado:** contenedor Linux Debian 13, Python 3.13.5  
**Resultado:** instalación de Manim no completada; el bloqueo es la ausencia de salida de red del contenedor. No se declara el render como realizado.

## Componentes presentes

- Python 3.13.5.
- FFmpeg 7.1.5 y ffprobe.
- pdfTeX / LaTeX, pdfLaTeX, LuaLaTeX y XeLaTeX.
- dvipng y pdftocairo.
- Pycairo 1.29.0, Cairo runtime 1.18.4 y cairocffi.
- Pango, Pangocairo, GLib y HarfBuzz runtime shared libraries.
- NumPy, SciPy, SymPy, Pillow, OpenCV, Shapely, NetworkX, SVGWrite, CairoSVG y pytest.

## Componentes ausentes

- Manim Community.
- ManimPango.
- Dependencias Manim que faltan en este Python: av, cloup, isosurfaces, mapbox-earcut, moderngl, moderngl-window, svgelements, screeninfo, skia-pathops, watchdog y colour.
- Headers y archivos pkg-config de Cairo/Pango para compilar extensiones nativas.
- dvisvgm.
- Blender y Ruff.

Pycairo sí está presente; no se debe marcar como ausente.

## Intentos reales de instalación

1. `apt-get update` — falló porque el resolver DNS no pudo resolver `deb.debian.org`.
2. Cambio temporal a DNS públicos 1.1.1.1 y 8.8.8.8 — sin resolución.
3. Prueba de conexión directa a IPs de Debian, PyPI, files.pythonhosted.org y GitHub — conexiones salientes rechazadas.
4. `python3 -m pip install manim==0.19.0` — falló antes de descargar, por `Temporary failure in name resolution` en PyPI.
5. `container.download` de páginas y artefactos oficiales/Piwheels — no descargó los archivos.
6. Cachés locales: no se encontraron wheels Manim, ManimPango, Pycairo ni paquetes APT necesarios.

El lock del repositorio ya fija `manim>=0.22.1` y resuelve Manim 0.22.1; el extra correcto es `cinema`. No se debe instalar 0.19.0 como sustituto.

## Verificaciones que sí se ejecutaron

- `py_compile` de la escena V3, renderer y validador — PASS.
- `production/manim/validate_cinematic_language_v3.py` — PASS tras montar el árbol de assets en la raíz esperada.
- Imagen del Nautilus: SHA-256 y dimensiones 1500×1024 verificados.
- DFT de 4096 bins, Nyquist único `k=-2048`, inversión, Parseval y cadena de nueve coeficientes más residuo — PASS.
- Ejemplos ROC/BIBO — PASS.
- LaTeX: un documento con Fourier y Transformada Z compiló con pdfLaTeX y se convirtió a SVG con `pdftocairo` — PASS. Esto no sustituye dvisvgm ni instala Manim.
- `bash -n` del instalador Linux — PASS.
- ZIP de instaladores: test CRC — PASS.

## Instaladores listos

- `scripts/cinema/install_v3_render_environment.ps1` — Windows, reutiliza el `.venv` existente, instala dependencias Python del extra `cinema`, valida FFmpeg/LaTeX/dvisvgm, corre pruebas y render V3 1080p60.
- `scripts/cinema/install_v3_render_environment.sh` — Debian/Ubuntu, instala paquetes nativos y sincroniza `uv.lock` sobre el entorno existente.

El script PowerShell no se ejecutó en esta sesión porque el contenedor es Linux y no tiene PowerShell ni acceso al Windows del usuario. El script Linux no se ejecutó hasta la instalación porque apt no puede alcanzar sus repositorios. Ambos scripts son mecanismos de bootstrap para un equipo con conectividad; no son prueba de instalación.

## Estado final

**Manim no quedó instalado en este contenedor.** No hay MP4 V3 generado. La validación matemática y el pipeline LaTeX→PDF→SVG disponible sí pasaron. El siguiente paso operativo es ejecutar el instalador en el `.venv` local del proyecto con conectividad a PyPI/winget o restaurar la salida de red del runner.