# DFT-STUDIO — CORRIGENDUM CIENTÍFICO-TÉCNICO DEL GUION

**Documento base:** `DFT-STUDIO_Guion_Definitivo(1).pdf` (30 páginas; 6 actos; 12 escenas; 36 planos).
**Tipo:** revisión controlada; no sustituye silenciosamente el documento base.
**Estado:** correcciones propuestas y auditadas parcialmente; faltan comprobaciones con varios artículos primarios.
**Revisión:** 2026-12-05.

## 1. Conflicto de versión editorial y producción

El PDF declara 12 escenas y 36 planos; estima 35:30–42:15 según velocidad de locución. El manifiesto remoto `production/manifests/scene_manifest.json` declara 49:00, 10 escenas, 41 planos, 60fps y 176.400 fotogramas. El ZIP contiene un storyboard de 42 escenas y 49:00, pero solo una prueba audiovisual de 24 segundos. Son tres revisiones divergentes. No deben fusionarse automáticamente ni rellenarse con pausas artificiales. Mantener cada documento versionado y resolver qué estructura será canónica antes de bloquear montaje y locución.

## 2. Plano 3.2 — truncamiento simétrico frente a selección por magnitud

La expresión `|k| ≤ K` define una banda simétrica de frecuencias. Ordenar términos por `|c_k|` define otra estrategia (selección de magnitud). Son operaciones distintas.

**Banda simétrica:**
\[
z_K[n]=\sum_{k=-K}^{K}c_k e^{j2\pi kn/N},
\qquad
\operatorname{RMSE}_K^2=\sum_{|k|>K}|c_k|^2
\]
para `c_k = FFT(z)[k]/N`, `RMSE` en las mismas unidades que las coordenadas.

**Selección de M términos:**
\[
S_M=\operatorname{arg\,topM}_{k}|c_k|,
\qquad
z_{S_M}[n]=\sum_{k\in S_M}c_ke^{j2\pi kn/N},
\qquad
\operatorname{RMSE}_{S_M}^2=\sum_{k\notin S_M}|c_k|^2.
\]
La animación de epiciclos puede ordenar los vectores por radio para su presentación, pero el modelo, el conjunto de términos y el error deben seguir declarando qué subconjunto se usa. No llames “K=32 banda” a una selección de los 32 mayores coeficientes.

## 3. DFT N=4096, Nyquist, simetría y c0

Con N=4096, los índices centrados son `k=-2048,…,2047`. El bin de Nyquist es único y aparece como `k=-2048` en el orden centrado. No existe un bin distinto `+2048`. K=2047 retiene 4095 coeficientes y omite el bin de Nyquist; la reconstrucción completa requiere los 4096.

Un contorno complejo `z[n]=x[n]+j y[n]` es una señal compleja. No tiene, en general, simetría hermítica `c[-k]=conj(c[k])`. Sí la tienen por separado las DFT de las secuencias reales x[n] e y[n].

\[c_0=\frac1N\sum_{n=0}^{N-1}z[n]\]
es la media de las muestras uniformes por longitud de arco (centroide de frontera discreta). No es, en general, el centroide de área de la máscara. El JSON auditado usa origen de imagen `(W/2,H/2)`, mientras que el PDF describe trasladar al centroide. Definir explícitamente un marco de coordenadas común y no confundir estos orígenes. La superposición con el raster requiere preservar la transformación de imagen; cualquier traslado al centroide debe ser global y reversible.

## 4. Exportación de coeficientes y pruebas independientes del Nautilus

El ZIP exporta 513 términos, `k=-256…+256`, aunque declara N=4096. El informe evalúa `K=2047` (4095 coeficientes), por lo que el JSON no permite reproducir ese cálculo ni la DFT completa. Debe exportarse la totalidad de los 4096 bins con convención y orden explícitos.

El `full_reconstruction_max_sample_error_px` declarado se obtiene de `ifft(fft(z))`, no reconstruyendo desde el JSON exportado. El `closure_error=0.0` está codificado como literal. El preview endpoint consistency residual se calcula como objetivo menos suma parcial y luego se suma de regreso; es una identidad tautológica y no una verificación independiente.

Requisitos: exportar los 4096 coeficientes complejos y mapping `fft_index ↔ signed_k`; reconstruir desde el JSON serializado y comparar contra las 4096 muestras originales; calcular RMSE, máximo error y predicción de Parseval usando el mismo subconjunto S; calcular continuidad/seam desde la geometría, polilínea simplificada y remuestreo; distinguir paso de muestreo de error topológico de cierre; no usar IoU frente a la máscara umbral como certificación anatómica.

## 5. Segmentación y validez del trazo

El ZIP selecciona un único componente de una máscara por umbral, después de hallar 56 componentes y descartar 55 pequeños. El IoU declarado compara el SVG con su propia máscara umbral; no es validación contra anotación independiente. La silueta es un modelo 2D visible, no una anatomía reconstruida.

Revisar máscara, overlay y los 55 componentes descartados. Algunos pueden ser ruido; otros podrían corresponder a tentáculos finos o fragmentos auténticos. No conectar extremos automáticamente ni fabricar puentes. Mantener un único trazo cerrado solo si la segmentación original define una región conectada continua; si existen elementos desconectados, declarar la decisión y su límite.

## 6. Plano 6.5 — matriz prolata DPSS

\[
T_{n,m}=\begin{cases}2W,&n=m,\\
\dfrac{\sin(2\pi W(n-m))}{\pi(n-m)},&n\ne m.\end{cases}
\]
\[\sum_{k=0}^{N-1}\lambda_k=\operatorname{tr}(T)=2NW.\]
Para N=1000 y W=1/8, 2NW=250. Karnik, Romberg y Davenport respaldan el conteo 244 en `[0.999,1)`, 744 en `(0,0.001]` y 12 en zona intermedia bajo esos umbrales.

El estimador multitaper promedia periodogramas formados con tapers DPSS. La reducción de varianza aproximada `1/K` depende de independencia/no correlación efectiva, ponderación y sesgo espectral; no es exacta y universal. Declarar normalización, unidades PSD, pesos, K y condiciones.

## 7. OLA / OLS

Para convolución lineal por FFT: `N_FFT >= N_x + N_h - 1`.

En OLS con bloque de entrada B y filtro M: `N_FFT >= B + M - 1`, `B=N_FFT-M+1`; descartar M−1 muestras contaminadas al inicio de cada convolución circular. En OLA se suman las colas solapadas. El guion debe declarar a qué longitud se refiere `N_bloque` y qué muestras se conservan.

## 8. Plano Z, ROC, BIBO y FIR

\[\text{BIBO estable}\iff\sum_{n=-\infty}^{\infty}|h[n]|<\infty.\]

La circunferencia unitaria debe estar incluida en la región de convergencia para que exista respuesta en frecuencia estable. Para sistema racional causal reducido, todos los polos deben estar estrictamente dentro del círculo unitario.

Un FIR con coeficientes finitos es BIBO estable, pero no todo FIR tiene fase lineal. La fase lineal generalizada requiere respuesta impulsional simétrica o antisimétrica. La ubicación de polos en el origen no impone esa simetría.

**Reemplazo recomendado para la locución del Plano 8.3:**

> «Un filtro FIR tiene respuesta impulsional finita y, por tanto, es BIBO estable si sus coeficientes son finitos. Su fase será lineal solo cuando la respuesta impulsional sea simétrica o antisimétrica respecto de su punto medio. Un filtro de media móvil cumple esa condición por su simetría; un FIR arbitrario no. En los sistemas IIR, la ubicación de los polos y la región de convergencia determinan la estabilidad. La transformación bilineal introduce deformación de frecuencia, que debe compensarse mediante prewarping cuando el diseño lo exige».

## 9. Transformación `z=e^(sT_s)`

La aplicación exponencial es periódica en la parte imaginaria: `e^((s+j2πm/T_s)T_s)=e^(sT_s)`, m entero. No es globalmente inyectiva. No describirla como cambio de coordenadas global uno-a-uno.

## 10. MAF de Terriche et al.

Para `H_MAF(z)=(1/N_k)(1-z^{-N_k})/(1-z^{-1})`, z=1 es singularidad removible y `H_MAF(1)=1`. Los ceros no triviales están en `z_m=e^{j2πm/N_k}`, m=1,…,N_k−1; la respuesta impulsional finita implica estabilidad BIBO.

Existe ambigüedad en las tres ventanas: los valores transcritos `0.02/2 s`, `0.02/4 s`, `0.02/2 s` suman 25 ms, mientras que otra parte declara `T_W=20 ms`. No afirmar “un ciclo” ni sustituir valores hasta resolverlo en artículo primario, ecuaciones y figuras.

## 11. Heisenberg/Gabor frente a Rayleigh, DPSS y CDI

\[\sigma_t\sigma_\omega\ge\frac12\]
para variables duales tiempo y frecuencia angular, con igualdad para gaussianas bajo la convención indicada. Esta cota no es la misma que Rayleigh (respuesta de un sistema de formación de imagen/apertura), DPSS (operador de concentración tiempo-banda) o CDI (condicionamiento de problema inverso).

**Reemplazo recomendado para locución del Plano 12.1:**

> «La incertidumbre de Gabor–Heisenberg establece una cota para la dispersión conjunta temporal y espectral de una señal; no es una fórmula universal de resolución espacial ni sustituye el criterio de Rayleigh. Las secuencias DPSS plantean otro problema: maximizar la concentración de energía en una banda para una duración finita. Y en CDI, la pérdida de información por el beamstop puede conducir a un problema inverso mal condicionado, cuyo crecimiento debe analizarse mediante el operador, el muestreo y la regularización. Son tres límites relacionados por el análisis armónico, pero matemáticamente distintos».

## 12. QFT de diagnóstico de cojinetes

La motivación de Egole Rikam et al. es preservar la estructura conjunta del vector espacial/polarización espectral de corrientes trifásicas, especialmente bajo desequilibrio. No afirmar que la FFT de señales reales pierde simetría hermítica por desequilibrio: cada canal real conserva la simetría conjugada de su DFT. La pérdida es de información conjunta al separar o analizar fases por separado.

El artículo debe revisarse en texto completo para fijar convención de producto cuaterniónico, lado del núcleo exponencial, orientación de ejes imaginarios, definición de QPSD y parámetros Stokes. Hasta entonces, no declarar validadas las fórmulas detalladas del guion. Las tasas LDA 94.2% y 93.8% solo se consideran datos reportados en el resumen consultado, no reproducidos.

## 13. DIII-D, FBG y trazabilidad de aplicaciones

Makowski & Victor (2021) tienen respaldo a nivel de resumen para adquisición 500 kHz, ventanas FFT de 100 puntos, respuesta 5 kHz y mejora temporal aproximada de 10× frente al lock-in analógico. Los detalles de cinco picos, diagnóstico y condiciones del disparo requieren cotejo completo con el artículo.

Dureck et al. (2025) respalda a nivel de metadatos/resumen un generador hidroeléctrico de 370 MVA y una instalación FBG en el estator. Los detalles de 12 sensores, 21 h, 1000 Hz, transición de potencia, ventanas PSD y silueta K-means 0.597 permanecen sin verificar contra el artículo completo.

No se ha inspeccionado el corpus completo de 57 PDFs. La declaración del PDF no demuestra que cada cifra del guion haya sido contrastada con fuente primaria.

## 14. Plano 12.2 — limpieza editorial

Eliminar por completo de la locución la nota interna de estudio que aparece en medio del párrafo del Plano 12.2 (instrucción literal de lectura/nota de grabación). No debe pasar a locución ni subtítulos.

## 15. Estado de producción del Nautilus

El ZIP contiene fuente real, máscara, SVG, JSON y preview, pero no un largometraje. Su validación declara explícitamente que solo está aprobado para handoff, no para aprobación final de la película. La reconstrucción es una silueta 2D, no un modelo tridimensional ni las cámaras internas de la concha. El JSON parcial de coeficientes y las verificaciones tautológicas descritas en §4 impiden utilizar sus métricas como certificación final.

## 16. Referencias primarias para continuar

- Karnik, Romberg & Davenport (2021), DOI 10.1016/j.acha.2021.04.002, https://arxiv.org/abs/2006.00427.
- Makowski & Victor (2021), DOI 10.1063/5.0043325, https://pubmed.ncbi.nlm.nih.gov/33819981/.
- Egole Rikam, Bitjoka & Nketsa (2022), DOI 10.1016/j.ymssp.2021.108656, https://www.sciencedirect.com/science/article/abs/pii/S0888327021009821.
- Dureck et al. (2025), DOI 10.1109/LSENS.2025.3637206.
- Terriche et al. (2022), DOI 10.1016/j.apenergy.2021.118151, https://vbn.aau.dk/files/459353128/1_s2.0_S0306261921014264_main.pdf.

Este corrigendum requiere nuevas comprobaciones primarias antes de aprobar locución, ecuaciones o render. No sustituye revisión por pares ni demuestra reproducción de los artículos.