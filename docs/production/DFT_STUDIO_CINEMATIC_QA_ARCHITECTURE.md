# DFT-STUDIO — Cinematic QA Engine

## Propósito

El Cinematic QA Engine evalúa cada plano del guion antes de aceptar un máster.
Separa integridad de medios, movimiento medido, predictores perceptuales y
revisión cinematográfica. No produce una única nota universal de «calidad
cinematográfica»: los modelos usan escalas y dominios de entrenamiento diferentes.

## Arquitectura

| Capa | Implementación | Papel en el gate |
|---|---|---|
| Integridad de medios | FFprobe + decodificación FFmpeg completa | Gate estricto: stream, 1920×1080, 60 fps, duración y decodificación |
| Motion QA | Flujo óptico denso Farneback de OpenCV por plano | Gate estricto: los planos que esperan movimiento no pueden permanecer congelados |
| VBench | API oficial VBench.evaluate(..., mode="custom_input") en otro intérprete Python | Predictor auxiliar, salvo que el perfil lo marque como obligatorio |
| DOVER | evaluate_one_video.py -f en entorno separado | Estimación auxiliar de calidad estética/técnica |
| CineTech review | Paquete de siete dimensiones, frames muestreados, evidencia y timecodes; revisión humana o MLLM | Obligatorio para el perfil release |
| VMAF | FFmpeg libvmaf solo cuando se proporciona un vídeo de referencia real | Fidelidad respecto de referencia; nunca se ejecuta como métrica no referenciada |

El motor escribe CINEMATIC_QA_REPORT.json y CINEMATIC_QA_SCORECARD.md.
Cada hallazgo identifica el plano, criterio, evidencia y valor medido. El
renderizador del máster ejecuta el perfil render_gate.json antes de conformar
audio y empaquetar la entrega. Un gate nativo fallido detiene la compilación.

## Integraciones y límites

### VBench

El adaptador llama la API oficial en un intérprete independiente:

~~~python
from vbench import VBench
bench = VBench(device, full_info_json, output_dir)
bench.evaluate(
    videos_path=video_path,
    name=run_name,
    dimension_list=dimensions,
    mode="custom_input",
)
~~~

DFT-STUDIO habilita en el perfil de ejemplo motion_smoothness, dynamic_degree,
aesthetic_quality e imaging_quality. VBench documenta seis dimensiones para
vídeos propios; no se solicitan silenciosamente dimensiones semánticas que no
admite custom_input. Se conserva el JSON bruto y no se normaliza como nota de
escuela de cine.

Instala VBench en otro entorno, no en el .venv de Manim. Ejemplo Windows:

~~~powershell
py -3.11 -m venv .venv-vbench
.\.venv-vbench\Scripts\python.exe -m pip install --upgrade pip
.\.venv-vbench\Scripts\python.exe -m pip install torch torchvision
.\.venv-vbench\Scripts\python.exe -m pip install vbench
~~~

Configura providers.vbench.enabled=true y providers.vbench.python en el perfil
seleccionado con la ruta absoluta a .venv-vbench\Scripts\python.exe. Si el
paquete no incluye VBench_full_info.json, configura full_info_json con la ruta
al archivo oficial.

### DOVER

El adaptador llama el script oficial de inferencia de un vídeo con la opción -f,
que solicita la puntuación fusionada en [0,1]. Configura repo_dir, python,
opt_config y device en el perfil. Instala el repositorio oficial y sus pesos
en un entorno separado. DOVER fue entrenado para calidad de vídeos UGC: para
animación matemática vectorial es una segunda opinión, no un veredicto
cinematográfico autoritativo.

### CineTechBench

CineTechBench proporciona dimensiones cinematográficas anotadas por expertos:
escala de plano, ángulo, composición, movimiento de cámara, iluminación, color
y distancia focal. Su repositorio oficial evalúa tareas de benchmark con datos
preparados y pipelines específicos. No es un calificador universal de cualquier
vídeo DFT-STUDIO con un comando. Por eso DFT-STUDIO implementa un contrato de
revisión compatible, sin afirmar que ejecuta el benchmark oficial: tres frames
muestreados por plano, intención visual/de cámara, siete ratings (1–5),
confianza, evidencia escrita y timecode dentro del plano. Un revisor humano o un
MLLM externo puede completar el JSON. El perfil release falla hasta que todos
los planos tengan evidencia completa.

### VMAF

VMAF solo se ejecuta si se proporciona --reference-video y la compilación local
de FFmpeg contiene libvmaf. Compara un vídeo procesado con una referencia; no
puede juzgar una animación aislada sin referencia.

## Instalación en el entorno actual del proyecto

No reemplaces el .venv de Manim ni instales PyTorch/Detectron2 en él. El núcleo
local QA utiliza el conjunto visual-engineering del repositorio:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements\visual-engineering.txt
~~~

FFmpeg y FFprobe deben estar en PATH. OpenCV es obligatorio para el gate nativo
de movimiento. VBench y DOVER son entornos opcionales configurados por rutas
absolutas.

## Flujo Windows / PyCharm

Inspeccionar dependencias:

~~~powershell
python -m production.cinematic_qa.cli doctor
~~~

Evaluar el preview actual del Acto I (14 segundos por plano):

~~~powershell
python -m production.cinematic_qa.cli evaluate --video outputs\DFT_STUDIO_V3_FULL_FILM\acts\DFT_STUDIO_V3_ACT_01_PREVIEW_1080p60.mp4 --timing-mode preview --act 1 --profile production\cinematic_qa\profiles\preview.json
~~~

Generar el paquete de revisión CineTech:

~~~powershell
python -m production.cinematic_qa.cli prepare-review --video outputs\DFT_STUDIO_V3_FULL_FILM\acts\DFT_STUDIO_V3_ACT_01_PREVIEW_1080p60.mp4 --timing-mode preview --act 1 --profile production\cinematic_qa\profiles\preview.json
~~~

El paquete se escribe en outputs/DFT_STUDIO_V3_FULL_FILM/qa/cinetech_review.
Completa las puntuaciones y evidencias en CINETECH_REVIEW_PACKET.json usando
frames observados, no suposiciones. Valida la revisión:

~~~powershell
python -m production.cinematic_qa.cli validate-review --review outputs\DFT_STUDIO_V3_FULL_FILM\qa\cinetech_review\CINETECH_REVIEW_PACKET.json --timing-mode preview --act 1
~~~

Para evaluar el máster completo con el gate de lanzamiento, utiliza
profiles/release.json y pasa la revisión CineTech completa mediante --review.
Este perfil es deliberadamente más estricto que el de preview.

## Semántica del gate

- FAIL: falló una condición técnica/de movimiento estricta, o un provider/review
  marcado como obligatorio no superó la validación.
- PASS: todas las condiciones obligatorias pasan. Los providers opcionales
  pueden estar omitidos.
- WARNING: fallaron providers auxiliares o hay hallazgos no bloqueantes.
- SKIPPED: un provider de modelos no está habilitado o VMAF carece de referencia.

La razón de movimiento activo y el máximo de congelamiento son parámetros
explícitos del perfil, no umbrales aprendidos ocultos. El informe por plano
incluye las mediciones sin procesar para calibrar los umbrales contra planos
de referencia aprobados.
