# ESCENA 04 — Inconsistencia del Periodograma, Welch y Cuantización Binaria de 1 Bit

**Identificador:** `PELICULA-04` · `SC04`  
**Timecode global:** 10:16–13:36  
**Duración:** 200 s exactos · 12 000 fotogramas · 60 FPS  
**Render objetivo:** 1920 × 1080 · H.264 · yuv420p  
**Clase Manim:** `Scene04PeriodogramWelch1Bit`  
**Clasificación de evidencia:** S1 (simulación sintética reproducible). No se afirma reproducir mediciones reales ni el código experimental de Yakimov.

## Propósito científico

La escena muestra tres afirmaciones separadas y cuantificables:

1. Aumentar el registro mejora la resolución de la rejilla, pero no hace consistente al periodograma ordinario: en la zona plana de ruido la varianza relativa punto a punto permanece de orden uno.
2. Welch reduce la varianza promediando periodogramas modificados de segmentos solapados, a costa de ensanchar la resolución asociada a la longitud de segmento.
3. Con dither uniforme independiente, el comparador de signo de un bit satisface `E[y[n] | x[n]] = x[n]/A` dentro del rango dinámico. Esta identidad no autoriza por sí sola a igualar las PSD: `E[y[n]^2 | x[n]] = 1` difiere del término de retardo cero de `x[n]/A`, y ese exceso debe corregirse en la normalización espectral.

La simulación usa dos resonadores AR(2) independientes, centrados en 120 Hz y 165 Hz, más ruido blanco aditivo. Se representa explícitamente como un **banco de dos componentes AR(2)**: un AR(2) real de segundo orden tiene un único par de polos conjugados y, por tanto, no modela dos resonancias positivas independientes. Esta elección conserva el fenómeno requerido sin atribuir una dinámica imposible a un único AR(2).

## Parámetros reproducibles

| Parámetro | Valor |
|---|---:|
| Semilla principal | `42` |
| Frecuencia de muestreo principal | 1000 Hz |
| Resonancias sintéticas | 120 Hz y 165 Hz |
| Radios de polos | 0.985 y 0.982 |
| Desviaciones estándar de innovación | 0.045 y 0.040 |
| Ruido blanco adicional (desv. estándar) | 0.030 |
| Burn-in por resonador | 4096 muestras |
| Escalado | `max(abs(x)) = 0.9 A`, con `A=1` |
| Longitudes del periodograma | 512, 2048 y 8192 |
| Realizaciones Monte Carlo para varianza | 100 |
| Welch principal | Hann simétrica, `L=256`, `D=128`, solapamiento 50 % |
| Normalización Hann | `U = (1/L) Σ w[n]²` |
| Segmentos Welch para `N=8192` | `K=63` |
| Longitudes para el compromiso | `L=64, 256, 1024` |
| Separación de tonos del ensayo de resolución | 10 Hz (120 Hz y 130 Hz) |
| Dither | Independiente `ξ[n] ~ U[-A,A]` |
| Realizaciones de dither para `E[y|x]` | 500 |
| Señal cuantizada | `y[n] = sign(x[n] + ξ[n]) ∈ {-1,+1}` |
| Ventana Welch para 1 bit | `L=256`, `D=128`, Hann |
| Ventana de salida a SC05 | `M=115` muestras a `fs=500 kHz` |

La PSD del banco AR(2) es analítica para el modelo sintético y se calcula en el módulo experimental. No es una PSD medida de laboratorio. Los periodogramas de distintas longitudes son prefijos de la misma realización estacionaria reproducible; la prueba de inconsistencia usa además 100 realizaciones Monte Carlo independientes de ruido blanco unitario.

## Ecuaciones de referencia

Periodograma (estimación de densidad, entrada real y espectro unilateral):

\[
I_N(f_k)=\frac{|\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/N}|^2}{f_s N}
\]

Welch, con ventana de energía `U` y segmentos `x_m[n]=x[n+mD]`:

\[
U=\frac{1}{L}\sum_{n=0}^{L-1}w^2[n],\qquad
I_m(f_k)=\frac{|\sum_{n=0}^{L-1}x_m[n]w[n]e^{-j2\pi kn/L}|^2}
{f_s\sum_{n=0}^{L-1}w^2[n]},\qquad
\hat P_W(f_k)=\frac{1}{K}\sum_{m=0}^{K-1}I_m(f_k).
\]

Para segmentos independientes, la cota ideal es `Var(P_W) ≈ Var(I_m)/K`. El solapamiento introduce dependencia entre segmentos vecinos, por lo que la escena no presenta `1/K` como igualdad exacta universal. La escala aproximada de resolución es `Δf ≈ fs/L`.

Dither uniforme:

\[
P(y=+1\mid x)=\frac{A+x}{2A},\quad
P(y=-1\mid x)=\frac{A-x}{2A},\quad
\mathbb E[y\mid x]=\frac{x}{A},\quad |x|\le A.
\]

Con dither independiente por muestra, para `n ≠ m`:

\[
\mathbb E[y[n]y[m]\mid x]=\frac{x[n]x[m]}{A^2},
\qquad \mathbb E[y[n]^2\mid x]=1.
\]

En un segmento y ventana dados, el exceso diagonal condicionado es:

\[
b_{0,m}=\frac{\sum_n w^2[n](1-x_m^2[n]/A^2)}{\sum_n w^2[n]}.
\]

La PSD unilateral de densidad sustrae `b₀,m/fs` en DC y Nyquist y `2b₀,m/fs` en bins interiores, y multiplica el resto por `A²`. La corrección se aplica **por segmento antes del promedio de Welch**; esto evita reemplazar la corrección ponderada de Hann por una varianza global no ponderada.

Para el cálculo por eventos, cada transición `t_i` produce `Δy_i = y[t_i]-y[t_i-1]`, de modo que:

\[
Y_w[k]=y[0]W_k(0)+\sum_i\Delta y_iW_k(t_i),\qquad
W_k(t)=\sum_{n=t}^{N-1}w[n]e^{-j2\pi kn/N}.
\]

La implementación tabula `W_k(t)` y suma/resta las contribuciones de los instantes de transición. Es una formulación discreta exacta para la secuencia finita cuantizada, inspirada por la perspectiva de eventos discretos; no se declara reproducción del estimador analógico ni del software de Yakimov.

## Desglose y ejecución por planos

Los intervalos usan fotogramas locales semiabiertos `[inicio, fin)`; el último fotograma renderizado es el 11 999.

| Plano | Timecode | Duración | Fotogramas locales | Contenido y sincronización |
|---|---|---:|---:|---|
| E4.1 | 10:16–10:48 | 32 s | 0–1919 | La primera lámina cian es el `rFFT` bruto SC03 de 256 muestras y 129 bins, bit a bit idéntico al contrato de salida. Después aparecen las láminas de periodograma `N=512, 2048, 8192` y la PSD teórica. HUD `Var{I_N(ω)} ↛ 0`. |
| E4.2 | 10:48–11:30 | 42 s | 1920–4439 | Ventanas Hann al 50 % y promedio acumulado; comparación `L=64,256,1024`. El caso `L=256` muestra `K=63`, `Δf=3.90625 Hz`. |
| E4.3 | 11:30–12:12 | 42 s | 4440–6959 | Dither ámbar, comparador `sign(·)`, tren `±1` y nube de 500 medias condicionales sobre la recta `E[y|x]=x/A`. |
| E4.4 | 12:12–12:56 | 44 s | 6960–9599 | Señal binaria segmentada en intervalos constantes, eventos `t_i`, suma/resta de transformadas de cola, comparación algebraica con DFT directa y alerta explícita del término de lag cero. |
| E4.5 | 12:56–13:36 | 40 s | 9600–11999 | Periodograma único, Welch, 1 bit corregido y PSD teórica; métricas calculadas en ejecución. Los últimos 8 s comprimen la composición hacia `M=115`, `fs=500 kHz` y cinco componentes simbólicas fuera de rejilla. |

## Sincronización global (puntos de control)

| Timecode | Fenómeno y HUD |
|---|---|
| 10:26 | Cascada de periodogramas; `Var{I_N(ω)} ↛ 0` |
| 10:56 | Ventanas solapadas; `U=(1/L)Σw²[n]` y promedio de segmentos |
| 11:18 | Selector `L`; `Var(P_W)≈Var(I_m)/K`, `Δf≈fs/L` |
| 11:48 | Comparador de un bit; `E[y|x]=x/A` |
| 12:30 | Eventos y corrección; `E[y|x]=x/A ⇏ P_yy=P_xx/A²` sin lag cero y escala |
| 13:12 | Tres estimadores y picos sintéticos de 120 Hz y 165 Hz |
| 13:28–13:36 | Ventana de 115 muestras; cinco componentes simbólicas off-grid para SC05 |

## Criterios de aceptación numérica

- `compute_welch_manual` coincide con `scipy.signal.welch` usando la misma ventana simétrica, `detrend=False`, `scaling='density'`, `nperseg=256`, `noverlap=128`, tolerancia absoluta/relativa `1e-12`.
- La integral discreta de cada PSD de segmento coincide con la potencia ponderada `Σ(xw)²/Σw²`.
- En 100 realizaciones de ruido blanco, la varianza relativa por bin del periodograma se mantiene de orden uno al crecer `N=512→2048→8192`.
- Con `N=8192`, `L=256`, `D=128`, `K=63`, la varianza relativa de Welch es al menos 15 veces menor que la del periodograma completo en la banda plana ensayada.
- En 500 realizaciones de dither, el error máximo sobre el conjunto de prueba de validación para `E[y|x]=x/A` es menor que 0.05.
- La PSD de un bit localiza los picos de 120 Hz y 165 Hz a no más de un bin de Welch (`fs/L=3.90625 Hz`).
- La DFT evaluada por eventos coincide con la DFT directa de la misma secuencia binaria y ventana dentro de `1e-12`.
- La comprobación de tiempo del código exige exactamente 12 000 fotogramas.

## Lenguaje visual y sonido

- Fondo técnico `#0B101B`.
- PSD sintética teórica: blanco discontinuo `#F8FAFC`.
- Periodograma ordinario: rojo coral `#F43F5E` / gris acero para enfatizar rugosidad.
- Welch: cian `#38BDF8`; segmentos individuales como capas translúcidas.
- Tren binario: verde esmeralda `#10B981`; dither/eventos: ámbar `#F59E0B`.
- Pantalla: únicamente notación, ejes, unidades, rótulos breves y métricas calculadas. Locución independiente (aprox. 452 palabras a 140 ppm, con pausas hasta 200 s).
- Diseño sonoro: ruido filtrado áspero en E4.1; el acorde se estabiliza con la acumulación Welch; pulsos digitales suaves durante la cuantización y los eventos. El render Manim no mezcla narración ni audio final.

## Fuentes, procedencia y límites

- Especificación narrativa y parámetros: `PELICULA.docx`, Escena 4, secciones 1–9.
- Welch, P. D. (1967). “The Use of Fast Fourier Transform for the Estimation of Power Spectra: A Method Based on Time Averaging Over Short, Modified Periodograms”. *IEEE Transactions on Audio and Electroacoustics*, 15(2), 70–73. DOI: `10.1109/TAU.1967.1161901`.
- Yakimov, V. N. (2021). “Periodogram Estimating the Spectral Power Density Based upon Signals’ Binary-Sign Stochastic Quantization Using Window Functions”. *Informatics and Automation*, 20(2), 341–370. DOI: `10.15622/ia.2021.20.2.4`.

La implementación de este repositorio es S1: los procesos y el espectro comparativo son sintéticos. El módulo discreto-evento es una implementación propia y verificable de una descomposición por saltos de una secuencia binaria; no se le atribuye equivalencia completa con el algoritmo de Yakimov para señales analógicas. La salida de cinco frecuencias para DIII-D queda simbólica y no escala hasta que SC05 proporcione sus datos/valores validados.

## Continuidad efectiva con SC03

La rama compartida contiene ahora el contrato `production/manifests/pelicula_41m36/transitions/SC03.json` y la implementación `src/dft_studio/experiments/scene_03_circular_conv_ola_ols_fft.py`. Su salida exacta especifica `run_scene03_experiment(seed=2026)`, `stochastic_signal` de 256 muestras y `stochastic_spectrum = abs(numpy.fft.rfft(stochastic_signal))` con 129 bins. SC04 regenera la misma secuencia NumPy por contrato; `test_sc03_boundary_state_is_preserved_bit_for_bit` compara las muestras, magnitudes y orden de bins con igualdad exacta. E4.1 consume el espectro bruto como primera lámina cian, sin promediarlo, suavizarlo ni renormalizarlo. La escala física de frecuencia no está en SC03: SC04 declara `fs=1000 Hz` para convertir `k` a coordenada visual `f_k=k fs/256`; los datos heredados permanecen intactos.

La escena SC05 aún debe proporcionar las frecuencias y fases físicas de mezcla DIII-D. Por eso el último plano mantiene cinco componentes simbólicas y no inventa valores.