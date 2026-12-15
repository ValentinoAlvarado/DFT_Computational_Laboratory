# PELÍCULA-03 — Escena 3

## Convolución circular vs. lineal (OLA/OLS) y factorización radix-2 (FFT)

**Película:** *El espectro y el plano complejo*
**Timecode global:** 06:46–10:16
**Duración:** 210.0 s · 12 600 fotogramas a 60 FPS
**Máster previsto:** 1920 × 1080 · 60 FPS · H.264 / yuv420p
**Clase Manim:** `Scene03CircularConvOlaOlsFFT`
**Evidencia:** demostraciones sintéticas reproducibles S1; no se atribuyen a un artículo ni a un laboratorio.

---

## 1. Objetivo científico, problema e hipótesis

La escena demuestra tres conexiones algebraicas:

1. El producto punto a punto de dos DFT de longitud `N`, seguido de la IDFT, produce convolución circular en el grupo cíclico \(\mathbb Z_N\). Las muestras lineales cuyo índice supera `N−1` se pliegan módulo `N` y contaminan el comienzo de la salida.
2. Para soportes finitos de longitudes `N₁` y `N₂`, el relleno de **ambas** secuencias a una longitud `N ≥ N₁ + N₂ − 1` evita el aliasing circular en todo el soporte de la convolución lineal. Para secuencias largas, OLA y OLS recuperan la misma salida lineal exacta por bloques.
3. Cooley–Tukey radix-2 DIT factoriza la misma DFT. Para `N` par, separa muestras pares e impares y combina sus transformadas de longitud `N/2` mediante mariposas y factores de giro.

La confusión práctica que se corrige es doble: el producto de espectros DFT no representa automáticamente convolución lineal; y FFT no es una transformada distinta de la DFT, sino un algoritmo para calcularla.

## 2. Guion y progresión matemática

### E3.1 — El producto espectral y el anillo modular (06:46–07:18, 32 s)

**Locución propuesta:** «Al multiplicar dos espectros DFT punto a punto y volver al tiempo, el teorema de la convolución oculta una trampa geométrica. Como las raíces de la unidad son periódicas módulo N, los desplazamientos temporales no salen hacia el infinito: dan la vuelta sobre un anillo de N posiciones. Si la suma de longitudes supera a N, la cola final de la respuesta se pliega y contamina las primeras muestras.»

**Pantalla:** dos anillos concéntricos discretos; secuencia `x₁` fija en cian y `x₂` giratoria en ámbar; el término que excede el anillo reaparece en la celda inicial en coral.

\[
 y_{\rm circ}[n]=\sum_{m=0}^{N-1}x_1[m]x_2[(n-m)\bmod N].
\]

**Demostración S1:** `N=8`, `N₁=7`, `N₂=4`; la salida lineal tiene longitud 10. Las muestras lineales de índices 8 y 9 se pliegan a los índices circulares 0 y 1. La magnitud del residuo depende de los arrays reproducibles del módulo, no de cifras escritas a mano.

### E3.2 — Espacio de guarda y recuperación lineal (07:18–07:52, 34 s)

**Locución propuesta:** «Para evitar este aliasing temporal, abrimos espacio de guarda en el anillo. Si la primera secuencia mide N uno y la segunda N dos, su convolución lineal ocupa a lo sumo N uno más N dos menos un muestras. Al rellenar ambas secuencias con ceros hasta una longitud N mayor o igual que ese umbral, las colas caen dentro de la zona vacía de ceros y la convolución circular coincide exactamente con la lineal.»

**Pantalla:** dos filas de muestras extendidas; las celdas originales permanecen en cian/ámbar y el espacio de guarda aparece verde.

\[
N\geq N_1+N_2-1\quad\Longrightarrow\quad
 y_{\rm circ}[n]=y_{\rm lin}[n],\quad 0\leq n\leq N_1+N_2-2.
\]

Para la demostración se necesita `N≥10`; la longitud radix-2 escogida es `N=16`. El aviso en coral dice: «Rellenar solo una secuencia no garantiza N ≥ N₁ + N₂ − 1».

### E3.3 — Overlap-Add y Overlap-Save (07:52–08:32, 40 s)

**Locución propuesta:** «Cuando una señal es demasiado larga para procesarla de una sola vez, dividimos el flujo en bloques y filtramos con un FIR de longitud M usando FFT de tamaño N igual a L más M menos uno. En Overlap-Add, cada bloque de L muestras se rellena con M menos uno ceros y las colas salientes se suman al bloque siguiente. En Overlap-Save, solapamos M menos uno muestras a la entrada y descartamos las primeras M menos uno salidas corruptas, conservando exactamente L muestras válidas.»

**Parámetros del micro-ejemplo visual:** 20 muestras de entrada, `L=5`, `M=4`, por tanto `NFFT=8`. Son parámetros S1 explicitados para hacer verificable la geometría de los bloques, no cifras atribuidas a la fuente.

\[
N_{\rm FFT}\geq L+M-1.
\]

- **OLA:** cada bloque de cinco muestras se rellena con tres ceros. Se calcula su convolución lineal local y las tres muestras de cola se acumulan en el comienzo del segmento siguiente.
- **OLS:** el bloque de entrada contiene tres muestras históricas más cinco nuevas. Tras la IDFT se descartan las tres primeras salidas y se conservan las cinco válidas. Se procesa un bloque de vaciado al final para recuperar la cola FIR completa de `M−1` muestras.
- Ambos métodos se contrastan con `numpy.convolve(x, h, mode="full")`; la salida completa incluye el transitorio final.

**Pantalla:** dos carriles paralelos; OLA arriba (colas sumadas en verde), OLS abajo (primeras tres salidas descartadas en coral). Los dos carriles convergen a la misma secuencia.

### E3.4 — Cooley–Tukey DIT y mariposa radix-2 (08:32–09:12, 40 s)

**Locución propuesta:** «Tanto OLA como OLS dependen de calcular la DFT con rapidez. La FFT de Cooley–Tukey no es una transformada nueva: es una factorización algebraica exacta de la misma DFT. Cuando N es par, separamos las muestras de índice par y las de índice impar. Como W sub N al cuadrado equivale a W sub N medios, cada mitad se convierte en una DFT de tamaño mitad. Y gracias a la simetría de medio giro, una sola operación mariposa calcula simultáneamente las frecuencias k y k más N medios.»

\[
E[k]=\operatorname{DFT}_{N/2}\{x[2n]\},\qquad
O[k]=\operatorname{DFT}_{N/2}\{x[2n+1]\},
\]
\[
X[k]=E[k]+W_N^kO[k],\qquad
X[k+N/2]=E[k]-W_N^kO[k],
\]
\[
W_N^k=e^{-i2\pi k/N},\qquad W_N^2=W_{N/2}.
\]

El grafo visible usa `N=8`, entrada bit-reversed, tres etapas de mariposas y salida en orden natural. Cian identifica ramas pares; ámbar, impares y factores de giro. Una nota discreta distingue DIT de DIF: DIT presenta entrada bit-reversed y twiddle antes de combinar; DIF presenta salida bit-reversed y twiddle tras la diferencia.

### E3.5 — Recurrencia y escalamiento (09:12–09:50, 38 s)

**Locución propuesta:** «Al aplicar esta división recursivamente hasta bloques de tamaño uno, el costo obedece la recurrencia T de N igual a dos T de N medios más c N. Por el teorema maestro, el orden cae de N cuadrado a N logaritmo base dos de N. Para poco más de un millón de muestras, esto reduce los productos complejos no triviales de más de un billón a diez millones y medio: cinco órdenes de magnitud sin perder un solo bit de exactitud algebraica.»

\[
T(N)=2T(N/2)+cN\quad\Longrightarrow\quad T(N)=O(N\log_2N).
\]

**Conteo que se presenta con precisión:** para `N=2²⁰`, la DFT densa tiene `N² = 1 099 511 627 776` productos término-matriz; la FFT tiene `N/2·log₂N = 10 485 760` posiciones de twiddle en las mariposas. De esas posiciones, `N−1 = 1 048 575` corresponden al twiddle unidad y `9 437 185` son no unidad. La comparación es un modelo de conteo aritmético, no una predicción de latencia ni de tiempo de ejecución. La latencia real depende también de memoria, caché, vectorización y paralelismo.

### E3.6 — Validación y transición al análisis estocástico (09:50–10:16, 26 s)

**Locución propuesta:** «Con convolución lineal exacta por bloques y complejidad N log N, disponemos del motor completo para analizar señales deterministas arbitrariamente largas. Pero las señales reales del mundo físico —turbulencia, vibración o ruido eléctrico— no son deterministas. Al aplicarles la DFT surge una paradoja estadística: aumentar la longitud N no reduce la varianza del espectro.»

**Pantalla:** residuos de OLA/OLS y FFT calculados por ejecución; señal de ruido sintético que pasa de 64 a 256 muestras; su espectro FFT sin suavizado se amplía y queda como placa dominante de salida para E4.1.

La señal de salida se genera con `numpy.random.default_rng(2026)`, contiene `256=4×64` muestras y se etiqueta S1. La magnitud `abs(rfft(signal))` se conserva sin promediado ni suavizado: es la primera lámina que debe recibir E4.1.

## 3. Desglose y duración de planos

| Plano | Timecode | Duración | Composición y movimiento |
|---|---:|---:|---|
| E3.1 | 06:46–07:18 | 32 s | Cenital; dos anillos concéntricos. Zoom-out suave, rotación modular y cola coral que vuelve al inicio. |
| E3.2 | 07:18–07:52 | 34 s | Dos filas de secuencias y anillo extendido; paneo siguiendo las muestras que caen en el área de guarda verde. |
| E3.3 | 07:52–08:32 | 40 s | Dos carriles OLA/OLS paralelos; seguimiento bloque a bloque, solapamiento y convergencia de salidas. |
| E3.4 | 08:32–09:12 | 40 s | Grafo DIT de ocho puntos; acercamiento a mariposas y pulsos que recorren las aristas. |
| E3.5 | 09:12–09:50 | 38 s | Árbol de recursión y gráfica log-log; tilt/push-in hacia la separación de escalas. |
| E3.6 | 09:50–10:16 | 26 s | Tablero de residuos; la señal estocástica cuadruplica su longitud y el espectro rugoso queda a pantalla completa. |

**Control temporal:** `32 + 34 + 40 + 40 + 38 + 26 = 210 s`; a 60 FPS equivale a 12 600 fotogramas. El módulo Manim verifica el presupuesto de cada plano y el total de escena.

## 4. Diseño de experimentos reproducibles

### Experimento 3A — Convolución circular, lineal, OLA y OLS

- E3.1 usa secuencias sintéticas de longitudes 7 y 4, anillo `N=8`, salida lineal de longitud 10 y extensión radix-2 `N=16`.
- E3.3 usa un micro-ejemplo sintético de 20 muestras, FIR Hamming de 4 taps, `L=5` y `NFFT=8`.
- Validación cuantitativa complementaria: señal determinista sintética de 256 muestras (dos sinusoides y pulso gaussiano), FIR pasa-bajos Hamming de 17 taps y OLA/OLS con `L=64`, `NFFT=128`.
- `convolve_ola` y `convolve_ols` calculan con `numpy.fft.fft`/`numpy.fft.ifft`; la referencia independiente es `numpy.convolve(..., mode="full")`.
- Se miden los residuos máximos para la salida completa, incluidos los `M−1` puntos de cola.

### Experimento 3B — FFT radix-2 DIT

- Vector complejo determinista de ocho muestras; la salida de `fft_dit_radix2` se contrasta tanto con una matriz de Vandermonde construida explícitamente como con `numpy.fft.fft`.
- La métrica es el error relativo de norma 2.
- Para `N=2²⁰` se presenta el conteo teórico de DFT densa y radix-2. Se separan las posiciones de twiddle unidad de las no unidad.

**Rigor:** todos los datos implementados aquí son S1. Los parámetros exactos que no sobrevivieron a la extracción de las ecuaciones/tablas del DOCX se fijan explícitamente como defaults sintéticos en el módulo; no se presentan como medidas publicadas ni como reproducción R2.

## 5. Diseño visual

- Fondo técnico: `#0B101B`; retícula ortogonal tenue `#334155`.
- Cian `#38BDF8`: muestras pares, ramas pares y secuencia `x₁`.
- Ámbar `#F59E0B`: muestras impares, twiddles y secuencia `x₂`.
- Coral `#F43F5E`: aliasing circular, muestras descartadas en OLS y curva cuadrática de la DFT densa.
- Verde `#10B981`: zonas de guarda, muestras válidas y equivalencia OLA/OLS.
- Blanco marfil `#F8FAFC`: ecuaciones y datos activos.
- No se muestran párrafos narrativos en pantalla. Se limitan los rótulos a ecuaciones, unidades, índices y métricas calculadas.

## 6. Sincronización visual y matemática

| Timecode | Fenómeno | HUD sincronizado |
|---|---|---|
| 06:54 | La cola se pliega al inicio del anillo | \(y_{\rm circ}[n]=\sum_mx_1[m]x_2[(n-m)\bmod N]\) |
| 07:26 | Se abre el espacio de guarda | \(N\geq N_1+N_2-1\) |
| 08:02 | OLA suma colas al siguiente bloque | \(N_{\rm FFT}\geq L+M-1\) |
| 08:18 | OLS descarta las primeras `M−1` salidas | `discard[:M−1]`, `valid[M−1:]` |
| 08:42 | Separación par/impar y mariposa | \(X[k]=E[k]+W_N^kO[k]\) |
| 09:24 | Divergencia de complejidades | \(N^2\) frente a \((N/2)\log_2N\) |
| 10:02 | La señal estocástica se cuadruplica | `N: 64 → 256`, `seed=2026`, `|rfft(x)|` |

## 7. Sonido, locución y ritmo

- La película renderizada por Manim permanece silenciosa; la voz en off se graba y mezcla como pista independiente.
- E3.1: choque metálico breve, sincronizado con la colisión de la cola sobre la primera celda.
- E3.3: clic grave para cada bloque OLA y clic agudo para cada bloque OLS; el flush final debe sonar distinto y discreto.
- E3.4: cascada armónica descendente de tres etapas cuando se iluminan las columnas de mariposas.
- Ritmo: descubrimiento del aliasing (E3.1), resolución por guarda (E3.2), demostración operativa (E3.3), clímax algebraico (E3.4), escalamiento (E3.5) y apertura al ruido (E3.6).

## 8. Especificación técnica y validación

**Archivos previstos:**

- `src/dft_studio/experiments/scene_03_circular_conv_ola_ols_fft.py`
- `production/manim/v5/scene_03_circular_conv_ola_ols_fft.py`
- `tests/test_scene03_math.py`
- `production/manifests/pelicula_41m36/scenes/SC03.json`
- `production/manifests/pelicula_41m36/transitions/SC03.json`

**API experimental:** `circular_convolution`, `convolve_ola`, `convolve_ols`, `fft_dit_radix2`, `dft_vandermonde`, `radix2_operation_counts` y `run_scene03_experiment`.

**Pruebas:** envolvimiento modular; umbral de zero-padding; OLA/OLS contra `numpy.convolve`; entradas reales y complejas; longitudes no válidas; FFT radix-2 frente a Vandermonde y NumPy; conteo de operaciones; reproducibilidad S1.

**Comando de render previsto:**

```bash
uv run manim -qh --fps 60 -r 1920,1080 \
  production/manim/v5/scene_03_circular_conv_ola_ols_fft.py \
  Scene03CircularConvOlaOlsFFT
```

Un preview de baja resolución debe preceder a cualquier render de máster. La ejecución de pruebas numéricas no constituye aprobación visual del MP4.

## 9. Continuidad de entrada y salida

### Entrada — Escena 2 → Escena 3 (06:46)

- Fondo `#0B101B`, retícula técnica con opacidad baja.
- Dos anillos concéntricos de ocho posiciones, centro de composición `(0,-0.1)`, radios relativos `2.28` y `1.28`; índice cero a las 6 en punto e índices crecientes en sentido horario.
- Anillo/vector exterior en cian `#38BDF8`; anillo/vector interior en ámbar `#F59E0B`.
- La escena comienza con ambos anillos ya constituidos; no vuelve a introducir la tabla de ventanas ni la envolvente sinc.
- Movimiento heredado: el zoom al centro de los dos anillos de E2.6 termina exactamente en este encuadre.

### Salida — Escena 3 → Escena 4 (10:16)

- Señal estocástica sintética S1 de 256 muestras, generador `default_rng(2026)`.
- Espectro positivo `abs(rfft(x))`, 129 bins, sin suavizado ni promediado; debe permanecer rugoso.
- El objeto espectral es el último objeto dominante y se conserva como primera lámina de la cascada 3D de E4.1.
- La Escena 4 debe heredar los mismos datos y escalas; no debe recalcular ni sustituir el espectro al iniciar la cascada.

La especificación de los estados y de los límites de fotograma se conserva en `production/manifests/pelicula_41m36/transitions/SC03.json`.
