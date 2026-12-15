# Escena 2 — Truncamiento, núcleo sinc, fuga espectral y límite del zero-padding

**Identificación:** `PELICULA-02`
**Asignación:** 03:16–06:46 · 210 s · 12 600 fotogramas a 60 fps
**Clase Manim:** `Scene02LeakageWindowsZeroPadding`
**Máster previsto:** 1920×1080 · 60 fps · H.264 / yuv420p
**Código numérico:** `src/dft_studio/experiments/scene_02_leakage_windows_zeropadding.py`
**Escena Manim:** `production/manim/v5/scene_02_leakage_windows_zeropadding.py`

La escena construye una explicación cuantitativa del truncamiento temporal, la fuga espectral, el compromiso entre ventanas y el límite de resolución del zero-padding. Todos los experimentos generados por el módulo son demostraciones sintéticas reproducibles (S1). Las métricas de Gao et al. (2022) se muestran como resultados publicados atribuidos a su fuente; no se presentan como un nuevo entrenamiento ni como una reproducción de datos EEG originales.

## Convenciones y jerarquía visual

Se conserva la art direction de la implementación real de la Escena 1: fondo `#07111D`, retícula `#26394C`, acento ámbar `#F4A261`, cian `#45C8DF`, verde `#63D6A5`, blanco y paleta cíclica de fase de ocho colores. El documento maestro propone un fondo `#0B101B` y otros tonos de acento; se prioriza la continuidad con el código que efectivamente renderiza la Escena 1.

La pantalla contiene solamente ecuaciones, símbolos, unidades, ejes, valores de experimentos y referencias cortas. La narración se graba en pista independiente. El rango dinámico espectral principal es 0 a −70 dB, con retícula cada 10 dB. La curva DTFT es blanca translúcida y los marcadores de DFT son pickets discretos.

## Convención matemática

Para una exponencial compleja finita de frecuencia normalizada \(\alpha\):

\[
x[n]=e^{i2\pi\alpha n/N},\qquad n=0,\ldots,N-1,
\]

\[
X[k]=\sum_{n=0}^{N-1}e^{i2\pi(\alpha-k)n/N}.
\]

Si \(\alpha=k_0\in\mathbb{Z}\), los fasores de la correlación se alinean en el bin \(k_0\). Si \(\alpha\notin\mathbb{Z}\), dejan de cerrar por cancelación y se distribuye energía entre bins. La energía total no desaparece: para la DFT sin normalizar,

\[
\sum_{k=0}^{N-1}|X[k]|^2
=N\sum_{n=0}^{N-1}|x[n]|^2.
\]

El truncamiento rectangular es multiplicación en tiempo:

\[
x_w(t)=x(t)\operatorname{rect}\left(\frac{t}{T}\right),
\]

que en frecuencia produce convolución con

\[
W_T(\omega)
=T e^{-i\omega T/2}
\operatorname{sinc}\left(\frac{\omega T}{2\pi}\right),
\qquad
\operatorname{sinc}(u)=\frac{\sin(\pi u)}{\pi u}.
\]

La fuga no es un error de la FFT: es consecuencia de observar durante un intervalo finito.

Para una ventana \(w[n]\), el ancho de banda equivalente de ruido se calcula, en bins, como

\[
\operatorname{ENBW}
=N\frac{\sum_{n=0}^{N-1}w[n]^2}
{\left(\sum_{n=0}^{N-1}w[n]\right)^2}.
\]

Los resultados de las ventanas se calculan con muestras finitas simétricas de longitud \(N=64\). Por ello, la Hann simétrica tiene ENBW finito \(1.5238095\) bins; el valor \(1.50\) corresponde a la Hann periódica / límite asintótico. El guion muestra ambos significados en lugar de afirmar que son idénticos.

El zero-padding a longitud \(M\) evalúa la misma DTFT en una rejilla más densa:

\[
X_{\mathrm{zp}}[k]
=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/M}
=X_{\mathrm{DTFT}}\left(\frac{2\pi k}{M}\right).
\]

El paso de rejilla \(f_s/M\) disminuye; el tiempo observado \(T=N/f_s\), el lóbulo principal físico y el contenido de información no aumentan.

## Experimentos y evidencia

### Experimento A — ruptura de coherencia y fuga

- **Entrada de continuidad:** DFT compleja \(N=32\), \(\alpha=2.5\), último estado de la Escena 1.
- **Demostración principal:** \(N=64\), \(f_s=64\ \mathrm{Hz}\), tono complejo de 10.0 a 10.5 Hz. El bin coherente es \(k=10\); el extremo off-bin queda a medio bin.
- **Cálculos:** DFT completa por NumPy, espectro normalizado en dB, suma de Parseval y trayectoria de suma fasorial.
- **Resultado mostrado:** para el tono coherente toda la energía cae en el bin 10, salvo redondeo; para 10.5 Hz los bins reciben energía no nula. Las métricas se calculan en ejecución.

La implementación real de Scene 1 ya entrega la gráfica con eje en dB `[-36, 0]` y \(\alpha=2.5\). Aunque el texto de continuidad de la Escena 2 describe una conversión desde escala lineal, el código de Scene 1 no produce ese estado lineal. Por ello, el primer plano conserva literalmente el último espectro de Scene 1 y extiende después el piso de visualización hasta −70 dB; no se fabrica una conversión inexistente.

### Experimento B — truncamiento rectangular, sinc y picket-fence

Se representa la señal multiplicada por la ventana rectangular, la envolvente sinc de frecuencia y los pickets discretos que muestrean el espectro. El movimiento de los pickets sobre la envolvente hace visible el error de muestreo de rejilla. Los pickets son muestras discretas; la curva fantasmal representa la función continua.

### Experimento C — Rectangular frente a Hann

Se usan ventanas simétricas \(N=64\) con respuesta calculada mediante FFT sobreamostrada. ENBW y lóbulos se calculan a partir de las muestras reales.

| Métrica | Rectangular (N=64) | Hann simétrica (N=64) |
|---|---:|---:|
| Primer lóbulo lateral | −13.254 dB | −31.467 dB |
| Ancho entre primeros nulos | 2.000 bins | 4.063 bins |
| ENBW finito | 1.000 bins | 1.52381 bins |
| Referencia asintótica ENBW | 1.00 | 1.50 |

El ensanchamiento del lóbulo principal y la disminución del nivel lateral se presentan simultáneamente. Hamming y Blackman se calculan también para la tabla de síntesis final.

### Experimento D — prueba negativa de resolución bajo zero-padding

- \(N=64\), \(f_s=64\ \mathrm{Hz}\), duración observada \(T=1\ \mathrm{s}\).
- Señal real sintética:
  \[
  x[n]=\cos\left(2\pi\frac{10.0}{64}n\right)
  +\cos\left(2\pi\frac{10.6}{64}n\right).
  \]
- Separación tonal: \(0.6\ \mathrm{Hz}\), inferior al paso físico de 1 Hz.
- Se comparan \(M=64,128,256,1024\) (factores 1, 2, 4 y 16).
- La referencia DTFT densa se evalúa directamente; el error entre la FFT zero-padded y la DTFT en sus puntos de muestreo se mantiene por debajo de \(10^{-12}\).
- El conteo de máximos locales se limita a la banda positiva \(9.8\)–\(11.0\ \mathrm{Hz}\), que contiene el lóbulo combinado de los dos tonos y no los lóbulos laterales externos.

La curva de la DTFT se mantiene fija mientras aumenta la densidad de muestras. El experimento no afirma que el zero-padding nunca ayude: muestra que refina la localización de un pico aislado, pero no aporta el tiempo de observación necesario para resolver dos tonos con separación sub-bin.

### Experimento E — SSVEP/SSMVEP y ZPFDCNN

Se genera un ejemplo EEG-like sintético, determinista (semilla 42), de nueve canales nominales —Pz, PO5, PO3, POz, PO4, PO6, O1, Oz, O2— y componentes de 11.6, 11.8 y 12.0 Hz. No son registros EEG reales ni una reconstrucción de los datos del artículo.

Para \(f_s=250\ \mathrm{Hz}\) y \(T=0.5\ \mathrm{s}\), \(N=125\) y el paso original de rejilla es 2 Hz. Con \(M=1000\), el paso de muestreo espectral pasa a 0.25 Hz. El texto de pantalla distingue explícitamente el refinamiento de la rejilla de la resolución física.

Las cifras publicadas para el conjunto SSMVEP y ventana de 0.7 s se presentan en un panel de procedencia separado:

| Método | Exactitud reportada | ITR reportada |
|---|---:|---:|
| ZPFDCNN | 89.84 % | 198.64 bit/min |
| msTRCA | 84.50 % | 178.49 bit/min |

Estas cifras son las reportadas por Gao et al. (2022), no resultados calculados a partir de la señal sintética de esta escena. Fuente: Gao et al., *A Zero-Padding Frequency Domain Convolutional Neural Network for SSVEP Classification*, DOI `10.3389/fnhum.2022.815163`.

**Control de consistencia de la fuente:** la Figura 4 del artículo muestra mapas BETA:SSVEP para una ventana de 1.0 s, mientras que el cálculo \(250\ \mathrm{Hz}\times0.5\ \mathrm{s}=125\) muestras es otro ejemplo de refinamiento de rejilla. La escena no mezcla ambas duraciones ni etiqueta la señal sintética como reproducción de la figura. Tampoco atribuye las métricas SSMVEP de 0.7 s al ejemplo de 0.5 s.

## Desglose temporal y animación

| Plano | Timecode relativo | Duración | Acción visual obligatoria |
|---|---:|---:|---|
| E2.1 | 00:00–00:30 | 30 s | Recibir el espectro N=32 de Scene 1, abrir el rango dB y revelar el residuo fasorial / fuga off-bin en N=64. |
| E2.2 | 00:30–01:10 | 40 s | Señal truncada arriba; núcleo sinc y pickets DFT abajo; muestreo discreto de la envolvente. |
| E2.3 | 01:10–01:50 | 40 s | Morph Rectangular→Hann; curvas en dB, ancho entre nulos y ENBW calculados. |
| E2.4 | 01:50–02:30 | 40 s | Vector temporal con ceros añadidos; curva DTFT fija; pickets se densifican sin separar dos tonos subresueltos. |
| E2.5 | 02:30–03:06 | 36 s | Mapas sintéticos de 9 canales con y sin padding; panel de resultados publicados de SSMVEP, con procedencia separada. |
| E2.6 | 03:06–03:30 | 24 s | Tabla Rect/Hann/Hamming/Blackman se comprime; dos espectros se multiplican; eje temporal se pliega en anillo modular. |

La suma de duraciones es exactamente 210 s. El control de tiempo del código verifica la suma de `play`/`wait` y comprueba el presupuesto de 12 600 fotogramas a 60 fps.

## Sincronización narrativa y sonora

- **E2.1:** tono armónico puro que se vuelve áspero al desplazarse medio bin; la suma fasorial abierta acompaña la aparición de energía en bins vecinos.
- **E2.2:** clics discretos cuando los pickets muestrean los lóbulos de la sinc.
- **E2.3:** filtrado acústico suave al morph Rectangular→Hann; no se interpreta la caída de lóbulos laterales como ausencia de coste.
- **E2.4:** el pulso del metrónomo y una pausa tensa subrayan que el lóbulo único permanece unido bajo zero-padding.
- **E2.5:** textura electrónica discreta para el mapa de canales; los números publicados se identifican verbalmente como resultados del artículo.
- **E2.6:** las dos componentes espectrales adquieren un intervalo armónico; el envolvimiento modular introduce la transición a la convolución circular.

El audio no está incluido en el render de código: se entrega como pauta de diseño para una pista de sonido y narración independientes.

## Continuidad cinematográfica

### Entrada desde Scene 1 — 03:16

La implementación consultada de `Scene01UnitaryDFTParseval` cierra con `N=32`, \(\alpha=2.00\to2.50\), ecuación \(20\log_{10}(|X_\alpha[k]|/32)\), eje horizontal de 0 a 32 y eje vertical de −36 a 0 dB. El primer plano de esta escena reproduce el estado final \(\alpha=2.50\) con la misma longitud, encuadre y familia cromática. Después amplía el rango vertical a −70 dB para revelar el piso de fuga y cambia al experimento \(N=64\).

### Salida hacia Scene 3 — 06:46

Se entregan dos anillos concéntricos de 64 posiciones, con índices \(n\bmod64\), orientación frontal y centro común. El anillo exterior es el dominio de índices de la primera secuencia y el interior el de la segunda; la escena siguiente puede mapear el producto de espectros a la convolución circular y representar el envolvimiento de las colas. La Escena 2 no implementa operaciones de OLA/OLS ni otra parte de Scene 3.

## Pruebas matemáticas y límites de aceptación

1. Bin coherente frente a medio bin: concentración y derrame calculados, con Parseval conservado.
2. ENBW rectangular exactamente 1; ENBW Hann simétrica finita exacta para \(N=64\) y convergencia a 1.5 al crecer \(N\).
3. Nulos, ancho entre nulos y primer lóbulo lateral calculados por respuesta finita sobreamostrada.
4. Zero-padding igual a DTFT evaluada directamente en los puntos de la rejilla, error absoluto máximo inferior a \(10^{-12}\).
5. Dos tonos 10.0 y 10.6 Hz permanecen con un máximo local combinado en la banda especificada para los factores de padding probados.
6. La síntesis SSVEP de 9 canales se etiqueta S1 y se separa de las métricas reportadas.
7. Duración total: 210 s = 12 600 fotogramas a 60 fps.

La aprobación científica y numérica no sustituye la inspección humana del MP4 completo y de su hoja de contacto. El render final permanece pendiente hasta validar encuadres, etiquetas, solapamientos, movimientos y fotograma de salida.
