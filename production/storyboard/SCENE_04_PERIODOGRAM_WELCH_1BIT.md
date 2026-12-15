# ESCENA 04 — Inconsistencia del Periodograma, Welch y Cuantización Binaria de 1 Bit

**Identificador:** \`PELICULA-04\` · \`SC04\`  
**Timecode global:** 10:16–13:36  
**Duración:** 200 s exactos · 12 000 fotogramas · 60 FPS  
**Render objetivo:** 1920 × 1080 · H.264 · yuv420p  
**Clase Manim:** \`Scene04PeriodogramWelch1Bit\`  
**Evidencia:** S1 — demostración sintética determinista y reproducible. No son datos de laboratorio ni una reproducción de mediciones de DIII-D.

## Propósito científico

La escena separa tres afirmaciones:

1. Aumentar \(N\) mejora la resolución de la rejilla, pero no vuelve consistente al periodograma ordinario: la varianza relativa en zona plana permanece de orden uno.
2. Welch reduce varianza al promediar periodogramas modificados de segmentos solapados, a costa de resolución ligada a \(L\).
3. Con dither uniforme independiente, el comparador binario satisface \(\mathbb E[y[n]\mid x[n]]=x[n]/A\), si \(|x[n]|\le A\). Esto no implica por sí solo \(P_{yy}=P_{xx}/A^2\): el término de autocorrelación de lag cero difiere y requiere una corrección explícita.

**Decisión de modelado documentada.** El experimento sintético contiene dos resonadores AR(2) independientes centrados en 120 Hz y 165 Hz, más ruido blanco. Se denomina banco de dos componentes AR(2): un AR(2) real de segundo orden aislado posee un único par de polos conjugados y no puede representar dos resonancias estrechas independientes en esas frecuencias.

## Parámetros reproducibles

| Magnitud | Valor |
|---|---:|
| Semilla maestra | 42 |
| Frecuencia de muestreo del proceso | 1000 Hz |
| Registro de referencia | 8192 muestras |
| Resonancias sintéticas | 120 Hz y 165 Hz |
| Periodogramas de E4.1 | \(N=512,\ 2048,\ 8192\) |
| Welch principal | Hann, \(L=256,\ D=128\) |
| Segmentos completos | \(K=63\) |
| Resolución de rejilla Welch principal | 3.90625 Hz |
| Barrido de compromiso | \(L=64,\ 256,\ 1024\) |
| Dither | \(\xi[n]\sim\mathcal U[-A,A]\), \(A=1\) |
| Margen dinámico | \(\max |x[n]|=0.9A\) |
| Ensamble de esperanza condicional | 500 realizaciones |
| Ventana final heredable | \(M=115,\ f_s=500\,\mathrm{kHz}\) |

Welch usa la normalización de densidad \(U=\frac1L\sum_n w[n]^2\). La implementación manual se contrasta con \`scipy.signal.welch\` y con Parseval por segmento. El 50 % de solapamiento introduce correlación entre segmentos; la ley \(1/K\) se presenta como referencia ideal bajo independencia, no como igualdad exacta en presencia de solapamiento.

## Storyboard y presupuesto de fotogramas

Los intervalos locales son inclusivos al inicio y exclusivos al final. Los cambios de plano están incluidos en el presupuesto; no se añaden fotogramas extra.

| Plano | Timecode | Duración | Fotogramas | Desarrollo y movimiento |
|---|---|---:|---:|---|
| E4.1 | 10:16–10:48 | 32 s | 1 920 | Cascada 3D. Tres periodogramas \(N=512,2048,8192\), en capas separadas en Z; la curva teórica blanca no se desplaza. Órbita lateral corta. El ruido local no se aplana al crecer \(N\). |
| E4.2 | 10:48–11:30 | 42 s | 2 520 | Registro segmentado con ventanas Hann al 50 %. Se acumulan periodogramas modificados en cian. Morf entre \(L=64,256,1024\): segmentos cortos suavizan más pero fusionan los dos tonos cercanos; segmentos largos los separan con mayor rugosidad. |
| E4.3 | 11:30–12:12 | 42 s | 2 520 | Señal, dither y comparador de signo. Los pulsos \(\pm1\) aparecen muestra a muestra; el promedio condicional de 500 realizaciones se aproxima a la diagonal \(x/A\). |
| E4.4 | 12:12–12:56 | 44 s | 2 640 | Tren binario con marcas de transición \(t_i\), segmentos y acumulador de eventos. La DFT por saltos se contrasta con la suma discreta. Se detiene la animación en la alerta \(E[y\mid x]=x/A\not\Rightarrow P_{yy}=P_{xx}/A^2\) y corrección ponderada de lag cero. |
| E4.5 | 12:56–13:36 | 40 s | 2 400 | Comparación en dB de periodograma único, Welch, 1-bit corregido y referencia sintética. Métricas calculadas desde los arrays. Últimos 8 s: compresión a \(M=115\), ventana fuera de rejilla y cinco componentes simbólicos, sin asignarles frecuencias DIII-D inventadas. |

**Comprobación:** \(1920+2520+2520+2640+2400=12000\) fotogramas.

## Matemática que aparece en pantalla

### E4.1 — Periodograma

\[
I_N(\omega)=\frac{1}{N}\left|\sum_{n=0}^{N-1}x[n]e^{-j\omega n}\right|^2,
\qquad
\operatorname{Var}\{I_N(\omega)\}\not\to0.
\]

Los periodogramas usan ventana rectangular y normalización de densidad. El proceso de entrada es sintético, estacionario tras el burn-in de cada resonador.

### E4.2 — Welch

\[
\widehat P_W(f)=\frac1K\sum_{m=0}^{K-1} I_m(f), \qquad
\operatorname{Var}(\widehat P_W)\approx \frac1K\operatorname{Var}(I_m)
\]

La aproximación es cota de referencia ideal; los bloques Hann solapados no son independientes. El barrido de \(L\) mantiene la misma realización temporal y el mismo ruido para aislar el compromiso de longitud de segmento.

### E4.3 — Dither de un bit

\[
y[n]=\operatorname{sign}(x[n]+\xi[n])\in\{-1,+1\}, \quad
\xi[n]\overset{iid}{\sim}\mathcal U[-A,A]
\]

\[
P(y=+1\mid x)=\frac{A+x}{2A},\quad
P(y=-1\mid x)=\frac{A-x}{2A},\quad
\mathbb E[y\mid x]=\frac{x}{A}.
\]

### E4.4 — Eventos discretos y lag cero

Para una señal binaria ponderada por ventana, la DFT se expresa como valor inicial más contribuciones de saltos:

\[
Y_w[k]=y[0]W_k(0)+\sum_i\Delta y_iW_k(t_i), \quad
W_k(t)=\sum_{n=t}^{N-1}w[n]e^{-j2\pi kn/N}.
\]

Con dither independiente por muestra, para retardos distintos las esperanzas condicionales factorizarán; en el retardo cero, \(y[n]^2=1\). Para cada segmento \(m\), la corrección usada en este estimador discreto es:

\[
b_{0,m}=\frac{\sum_n w[n]^2\left(1-x_m[n]^2/A^2\right)}
                  {\sum_n w[n]^2}.
\]

El piso blanco unilateral asociado vale \(b_{0,m}/f_s\) en DC y Nyquist y \(2b_{0,m}/f_s\) en los bins interiores. Se corrige cada segmento con su ventana efectiva antes del promediado y luego se aplica el factor \(A^2\). No se resta un piso constante global aproximado.

### E4.5 — Métricas

Se calculan desde los resultados ejecutables: correlación entre las PSD de Welch y 1-bit corregida en 90–195 Hz, RMSE relativo y diferencia de localización de picos. Los valores mostrados son salidas del programa, no constantes transcritas. Los posibles valores negativos pequeños de un estimador insesgado tras la sustracción del lag cero se conservan en los datos; solo se limita el piso al representar dB.

## Dirección visual y sonoro

- Fondo técnico \`#0B101B\), retícula tenue y composición heredada; no introducir una interfaz gráfica nueva.
- Referencia teórica blanca \`#F8FAFC\`; periodograma coral \`#F43F5E\`; Welch cian \`#38BDF8\`; cuantización binaria verde \`#10B981\`; dither/eventos ámbar \`#F59E0B\`.
- Las tres láminas de la cascada deben permanecer separadas en Z y sin oclusión.
- Etiquetas cortas, ecuaciones y métricas; narración en pista independiente.
- E4.1: ruido blanco filtrado con resonancias, aspereza persistente. E4.2: transición gradual a textura estable, sin fingir independencia de segmentos. E4.3–E4.4: pulsos discretos y tonos suaves en transiciones. E4.5: reducción del ruido y barrido abierto hacia SC05.
- El MP4 de Manim será silencioso; la mezcla se entrega en stems separados.

## Continuidad

**Entrada (10:16).** La Escena 3 debe entregar el espectro FFT ruidoso de su última señal estocástica, con longitud cuadruplicada. Ese mismo espectro debe ser la primera capa de la cascada, no una nueva cortinilla.

**Limitación de integración detectada.** En la rama V5 de integración revisada no se encontró la escena SC03 implementada ni un artefacto serializado de su estado de salida. Esta escena incluye un fallback S1 con idéntica semántica visual; el contrato exige sustituirlo por la salida real SC03 cuando esté disponible.

**Salida (13:36).** Dos picos sintéticos estrechos sobre piso controlado se comprimen a \(M=115\) muestras y \(f_s=500\) kHz. Se marcan cinco componentes \(f_1,\ldots,f_5\) como esquema simbólico; sus frecuencias y fases permanecen nulas/no especificadas hasta que SC05 las derive de su modelo MSE validado. La transición de 8 s pertenece a E4.5 y no extiende el tiempo total.

## Evidencia, límites y criterios de aceptación

- [x] Código numérico separado de Manim.
- [x] Comparación manual Welch vs SciPy y Parseval.
- [x] Monte Carlo de inconsistencia del periodograma ordinario.
- [x] Reducción de varianza de Welch comprobada.
- [x] Esperanza condicional del cuantizador con 500 realizaciones.
- [x] DFT/eventos contrastada con DFT directa.
- [x] Corrección de lag cero ponderada por segmento.
- [x] Presupuesto de 12 000 fotogramas comprobado estáticamente.
- [ ] Ruff local: no ejecutado; Ruff no está instalado y no hay red para descargarlo.
- [ ] Preview 480p15, hoja de contacto y revisión humana: no ejecutados; ManimCE no está instalado en el entorno.
- [ ] Máster 1080p60: pendiente tras preview y revisión visual.
- [ ] Empalme exacto con SC03 y entrega del estado final al agente SC05: pendiente de los artefactos de esas escenas.

## Referencias

- Welch, P. D. (1967). “The Use of Fast Fourier Transform for the Estimation of Power Spectra: A Method Based on Time Averaging Over Short, Modified Periodograms”. *IEEE Transactions on Audio and Electroacoustics*, 15(2), 70–73. DOI: 10.1109/TAU.1967.1161901.
- Yakimov, V. N. (2021). “Periodogram Estimating the Spectral Power Density Based upon Signals’ Binary-Sign Stochastic Quantization Using Window Functions”. *Informatics and Automation*, 20(2), 341–370. DOI: 10.15622/ia.2021.20.2.4.

La implementación por eventos es una DFT discreta exacta expresada por saltos, inspirada en el método de eventos descrito por Yakimov; no se presenta como su código ni como una réplica de su sistema físico.
