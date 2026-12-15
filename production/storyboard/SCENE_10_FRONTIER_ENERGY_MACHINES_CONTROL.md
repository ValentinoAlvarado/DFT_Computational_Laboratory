# SCENE 10 — Aplicaciones de Frontera I

**Identificación:** PELICULA-10 / SC10  
**Timecode global:** 30:51–34:21  
**Ventana:** 210.0 s · 12 600 frames @ 60 FPS  
**Clase:** Scene10FrontierEnergyMachinesControl(ThreeDScene)  
**Render target:** 1920×1080, 60 FPS, H.264/yuv420p; narración en pista independiente.  
**Rama compartida:** `production/dft-studio-v4-4-render-audit`

## Criterio científico y estado de evidencia

La escena articula cinco escenarios de ingeniería mediante un principio común: una representación tiempo–frecuencia adecuada permite observar deriva, modulación, resonancias y respuesta mecánica que una métrica global o un controlador de baja tasa puede ocultar.

Las visualizaciones calculadas en este módulo son **S1 (demostraciones sintéticas reproducibles)**. El generador naval reproduce una trayectoria controlada de 60→64 Hz, el viento utiliza un proceso estocástico sintético y una descomposición Haar/Mallat, el caso FBG/PMSM contiene señales sintéticas y la suspensión es un modelo quarter-car didáctico de 2 GDL. Ninguno de estos objetos se presenta como registro de laboratorio ni como reconstrucción exacta de una figura publicada.

Los números atribuidos a los artículos se muestran como **valores publicados**, separados de cualquier telemetría S1. El bloque FBG del guion enumera 370 MVA, 12 sensores, 2 kHz, 310 MW/−5.6 MW, temperaturas de 80/55 °C y silueta 0.597, pero la referencia primaria que sustenta conjuntamente ese conjunto no está identificada en el material recibido. Por ello, el tratamiento del caso debe conservar una marca visible de atribución pendiente y no narrarlo como verificación independiente.

## Lenguaje visual común

- Fondo técnico: #0B101B; retícula ortogonal tenue.
- Fuga / respuesta fija degradada / modo compensador: coral #F43F5E y ámbar #F59E0B.
- Adaptación y control espectral: esmeralda #10B981 y cian #38BDF8.
- Sensores FBG y modos resonantes: violeta #A78BFA.
- HUD breve: variables, unidades, escalas y resultados. La argumentación reside en la locución separada.
- Cámara: perspectiva isométrica controlada en E10.1; vistas ortogonales sobrias en E10.2–E10.5. La salida no cambia la paleta ni introduce una interfaz ajena al resto de la película.

## E10.1 — Micro-red naval: deriva 60→64 Hz

**30:51–31:35 · 44 s · 2 640 frames**

Composición 2×2 de espectros 3D, con ejes comunes Frecuencia × tiempo de ventana × magnitud:

1. MPM, como referencia conceptual de pérdida de resolución de picos altos (el panel es esquemático, no implementa Matrix Pencil).
2. ST-FFT de ventana fija: fuga e interarmónicos visibles entre armónicos.
3. DFT estándar de 12 ciclos: resolución/estabilidad a costa de respuesta transitoria lenta.
4. ST-FFT adaptada: armónicos definidos durante el desplazamiento de 60 a 64 Hz, con ventana sincronizada al período instantáneo.

El instante de deriva se marca en t = 0.18 s. El HUD contiene f_s = 100 kHz, 60 → 64 Hz, 0.025 s y 12 ciclos. Los valores de 100 kHz, deriva y tiempos se atribuyen al estudio de Terriche et al. (2022). El experimento local usa señal sintética con frecuencia instantánea conocida; el panel de ventana adaptada es un **oráculo S1** para aislar el efecto de sincronizar el intervalo y no una implementación del estimador por autovalores del artículo. El panel MPM también está rotulado conceptual.

**Transición:** el eje de fluctuación pasa a ser la velocidad de viento y la vista se abre hacia la descomposición AM/FM.

## E10.2 — Parque eólico: separación tiempo–frecuencia

**31:35–32:15 · 40 s · 2 400 frames**

Pantalla partida 50/50. A la izquierda, potencia sintética, envolvente lenta (AM) y detalle turbulento multiescala. A la derecha, cascada de energía desde grandes vórtices hacia la región inercial y disipativa, seguida por la curva de transferencia:

\[
G_F(i\omega)=\frac{V_F}{(1+i\omega T_F)^{5/6}},\qquad
|G_F(i\omega)|=\frac{V_F}{[1+(\omega T_F)^2]^{5/12}}.
\]

La representación implementa descomposición Haar de soporte compacto y demuestra el decaimiento de alta frecuencia. El comportamiento observado por Wan et al. (2020) —disminución de la frecuencia central con la potencia media dentro de cierto rango y estabilización posterior— se presenta como resultado del artículo, no como inferencia de la señal sintética.

**Transición:** la curva de transferencia se convierte en banda de diagnóstico espectral de una máquina eléctrica.

## E10.3 — FBG en generador y accionamiento PMSM multirresonante

**32:15–32:57 · 42 s · 2 520 frames**

Dos paneles. Izquierda: esquema de generador con 12 puntos de sensado FBG y espectros PSD de dos regímenes generados sintéticamente. Se reservan los datos editoriales del guion 370 MVA, 2 kHz, 310 MW / −5.6 MW, 80 °C / 55 °C y silueta = 0.597 como datos atribuidos pendientes de referencia primaria; no son resultados del clasificador sintético. El rótulo de procedencia queda visible.

Derecha: excitación chirp, respuesta de un modelo sintético de cuatro masas y tres modos de resonancia por debajo de 500 Hz. El ajuste/visualización se restringe a la banda excitada; la región por encima de 500 Hz se trata como ruido fuera de banda y no como evidencia modal. Se cita Łuczak (2021) para la motivación del ajuste no lineal restringido.

**Transición:** el esquema multimasas se simplifica visualmente hasta un modelo vehicular de dos grados de libertad.

## E10.4 — Suspensión semiactiva y FDC a 1 Hz

**32:57–33:43 · 46 s · 2 760 frames**

Composición 45/55. Izquierda: modelo quarter-car esquemático con m_s, m_t, k_s, k_t y amortiguador variable c_a; bandas de interés 1–2 Hz (chasis) y 10–14 Hz (rueda). Derecha: cadena acelerómetro → STFT → decisión FDC → actualización de amortiguador cada 1.0 s, con tasa de sensor de 100 Hz.

El módulo S1 integra explícitamente las ecuaciones de movimiento y una política didáctica de selección del amortiguamiento basada en energía espectral por bandas. Sus métricas RMS se calculan desde la integración. Separadamente, el HUD muestra los resultados publicados por Wang, Guo y Pan (2026): al control a 1 Hz, mejoras de simulación de al menos 31.6% SMA, 46.3% SWS y 20.7% DTD, y hasta 18.3% SMA en banco experimental con amortiguador MR bajo carretera aleatoria compuesta. Estos porcentajes nunca se reemplazan por métricas de la simulación local.

**Transición:** el diagrama y sus bandas se retraen hacia un mosaico 2×2 de señales e imágenes.

## E10.5 — Síntesis y puente hacia bioseñales e imagen

**33:43–34:21 · 38 s · 2 280 frames**

Dolly-back hacia cuatro cuadrantes:

1. EEG/SSVEP con rejilla 11.6, 11.8, 12.0 Hz.
2. Cuantización estocástica binaria y[n] ∈ {−1,+1}.
3. MRI en espacio-k.
4. Imagen espectral en terahercios.

El primer cuadrante queda resaltado sin expandirse todavía. El siguiente plano de la película debe escalar exactamente ese cuadrante hasta ocupar el encuadre completo.

## Diseño sonoro y locución

La narración se graba como pista independiente. Referencias sonoras: pulso de 60 Hz que asciende a 64 Hz en E10.1; soplo de viento con modulación de amplitud en E10.2; chirp ascendente hasta 500 Hz en E10.3; ruido de carretera que se amortigua al entrar el FDC a 1 Hz en E10.4. El render Manim es silencioso y no genera ni simula pista de audio.

## Control temporal

| Plano | Duración | Frames | Inicio | Final |
|---|---:|---:|---:|---:|
| E10.1 | 44 s | 2 640 | 30:51 | 31:35 |
| E10.2 | 40 s | 2 400 | 31:35 | 32:15 |
| E10.3 | 42 s | 2 520 | 32:15 | 32:57 |
| E10.4 | 46 s | 2 760 | 32:57 | 33:43 |
| E10.5 | 38 s | 2 280 | 33:43 | 34:21 |
| **Total** | **210 s** | **12 600** | **30:51** | **34:21** |

## Comprobaciones reproducibles

- Micro-red: deriva controlada 60→64 Hz, marcas espectrales y comparación de fuga sobre un tono aislado (para no confundir energía real de interarmónicos con fuga de ventana).
- Viento: función de transferencia y decaimiento asintótico ω^(−5/6); descomposición multiescala Haar.
- FBG/PMSM: 12 sensores sintéticos y dos regímenes sintéticos; respuesta chirp con tres resonancias sintéticas acotadas a 500 Hz.
- Suspensión: integración causal del modelo 2-DOF/quarter-car, actualización a 1 Hz, damper disipativo, aceleración y recorrido RMS calculados.
- Duración: suma de las cinco rutinas Manim = 210 s; render y revisión de frame final quedan pendientes mientras Manim no esté instalado en el entorno de validación.

## Referencias de procedencia

- Terriche, Y. et al. (2022). *Power quality assessment using signal periodicity independent algorithms – A shipboard microgrid case study*. Applied Energy 307, 118151. DOI: [10.1016/j.apenergy.2021.118151](https://doi.org/10.1016/j.apenergy.2021.118151).
- Wan, J. et al. (2020). *Separation characteristics between time domain and frequency domain of wireless power communication signal in wind farm*. EURASIP Journal on Wireless Communications and Networking, 2020, 5. DOI: [10.1186/s13638-019-1573-3](https://doi.org/10.1186/s13638-019-1573-3).
- Łuczak, D. (2021). *Nonlinear Identification with Constraints in Frequency Domain of Electric Direct Drive with Multi-Resonant Mechanical Part*. Energies 14(21), 7190. DOI: [10.3390/en14217190](https://doi.org/10.3390/en14217190).
- Wang, Z., Guo, Y. & Pan, P. (2026). *A novel frequency-domain control strategy for semi-active suspensions with reduced hardware demands*. Mechanical Systems and Signal Processing 242, 113600. DOI: [10.1016/j.ymssp.2025.113600](https://doi.org/10.1016/j.ymssp.2025.113600).
- FBG 370 MVA case: reference not resolved from the supplied screenplay; do not mark as source-verified until its primary bibliography entry is supplied.