# SCENE 11 — Aplicaciones de frontera II: bioseñales, cuantización 1 bit e imagen computacional

**ID:** `SC11` · **Agente:** `PELICULA-11`
**Timecode:** `34:21–37:51` · **Duración:** `210.0 s` · **Máster:** `12 600 frames @ 60 FPS`, 1920×1080, H.264/yuv420p.
**Clase Manim:** `Scene11FrontierBiosignals1BitImaging` (`ThreeDScene`).
**Entrada:** mosaico 2×2 de SC10; el cuadrante EEG/SSVEP ocupa el encuadre.
**Salida:** cuatro nodos para SC12: NLSE, interfaz de Drude, estabilidad de von Neumann y grafo dirigido.

## Regla epistemológica y computacional

Los experimentos reproducibles del módulo son **S1 sintéticos**. No son datos clínicos EEG, adquisiciones MRI, medidas de radar ni experimentos THz. Las cifras extraídas de artículos se presentan separadas, identificadas como *source-reported*, y no se calculan desde las simulaciones S1. La reproducción R2 de cada artículo exige auditar condiciones, tablas/figuras, unidades y datos originales.

Advertencias de rigor que permanecen dentro de la producción:

1. Zero-padding densifica la rejilla de evaluación de la DTFT. No aumenta la duración observada, no estrecha el lóbulo principal físico y no transforma por sí solo dos tonos separados por 0.2 Hz en dos tonos físicamente resolubles cuando la ventana dura 0.5 s. La localización del máximo en una rejilla más fina no equivale a resolución física.
2. La identidad `E{sign(x+ξ)|x}=x/A` requiere `ξ~U[-A,A]` independiente y `|x|≤A`. La corrección lag-zero de este experimento usa la varianza condicional conocida de la señal sintética; es una corrección *oracle* de laboratorio, no una afirmación de que un ADC físico conoce `x[n]`.
3. El isomorfismo real de una matriz compleja es `[[W_R,-W_I],[W_I,W_R]]`. Esta representación no es, en general, una matriz antisimétrica. No reproducir literalmente esa descripción errónea en pantalla.
4. El plegamiento de espacio-k sí se demuestra exactamente con un fantoma sintético. No se presenta como salida de BGRAPPA.
5. La inversión de Fresnel S1 usa un campo completo y un operador inverso conocido. El 20% es el caso submuestreado publicado para la letra T; no es una reconstrucción comprimida implementada aquí ni se generaliza a H/Z.
6. Los tiempos/FLOPs de MIMO-SAR, NF de NASR y parámetros OAM se conservan como cifras atribuidas al documento/fuente, pendientes de auditoría primaria cuando no hay localizador verificable. No se etiquetan como resultados del render.

## E11.1 — SSVEP/BCI y zero-padding

**34:21–35:01 · 40 s · 2 columnas 50/50.** La entrada es el mosaico heredado; el cuadrante EEG se expande. A la izquierda, PSD de los estímulos 11.6, 11.8 y 12.0 Hz sin padding (`N=125`, `fs=250 Hz`, `Δf=2 Hz`): los máximos nativos colapsan sobre el bin de 12 Hz. A la derecha, la misma observación evaluada con `M=1000` (`Δf_grid=0.25 Hz`), con tres máximos de rejilla identificables. Un segundo régimen de un segundo usa `N=250`, `M=1250` y `Δf_grid=0.2 Hz`. La medición densa del ancho a −3 dB se mantiene independiente de `M`.

**HUD:**

\[
X_M[k]=\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/M},\qquad \Delta f_{grid}=f_s/M
\]

\[
\Delta f_{-3\,dB}\approx0.89f_s/N\quad\text{(ventana rectangular; invariante ante padding)}
\]

**Cifras de artículo (no S1):** BETA:SSVEP, ventana 1.0 s, 89.99% y 167.36 bit/min; SSMVEP, ventana 0.7 s, 89.84% y 198.64 bit/min. La pantalla debe marcar estas cifras como resultados publicados.

**Narración:**

> En una interfaz cerebro–computador, los estímulos visuales de once punto seis, once punto ocho y doce hercios se separan por apenas cero punto dos hercios. Una ventana EEG de medio segundo deja dos hercios entre bins y aparece el efecto picket fence. Añadir ceros densifica la evaluación espectral y localiza mejor el máximo, pero no estrecha el lóbulo físico ni crea información. ZPFDCNN reportó en BETA ochenta y nueve punto noventa y nueve por ciento de exactitud y ciento sesenta y siete punto treinta y seis bits por minuto; en SSMVEP, ciento noventa y ocho punto sesenta y cuatro bits por minuto.

**Audio:** pulsos sutiles cercanos a 12 Hz; tres alturas ligeramente distintas aparecen solo cuando el máximo interpolado se desplaza por la rejilla.

## E11.2 — Cuantización estocástica de un bit

**35:01–35:41 · 40 s · 55/45.** La izquierda muestra `x[n]`, el dither `ξ[n]` y el tren `y[n]∈{-1,+1}`. Los instantes de conmutación `t_i^Z` se obtienen de `diff(y)`, no de marcadores manuales. A la derecha, el cálculo multibit se transforma en una suma/resta de contribuciones de evento. La PSD corregida de 32 segmentos Welch se compara con la referencia flotante; el valor de correlación mostrado procede de la ejecución numérica.

**HUD:**

\[
y[n]=\operatorname{sign}(x[n]+\xi[n]),\quad \xi[n]\sim\mathcal U[-A,A]
\]

\[
\mathbb E\{y[n]\mid x[n]\}=x[n]/A,\quad |x[n]|\le A
\]

\[
Y[k]=y[0]S_0[k]+\sum_i\Delta y_iS_{t_i^Z}[k],\qquad \Delta y_i\in\{-2,+2\}
\]

**Nota de implementación:** `binary_dft_from_switch_events` contrasta esta identidad por eventos contra `numpy.fft.fft`. `binary_stochastic_welch_psd` utiliza la corrección lag-zero condicionada a la señal S1 conocida.

**Narración:**

> ¿Cuánto hardware requiere estimar un espectro? Sumemos a la señal un umbral aleatorio uniforme entre menos A y más A y conservemos solo el signo. Para entradas dentro del intervalo, la esperanza condicional del resultado es la señal dividida entre A. Aunque cada muestra es binaria y ruidosa, sus correlaciones conservan información espectral. Cada conmutación produce un salto de más o menos dos; la transformada se reorganiza como una suma de contribuciones asociadas a esos eventos. La corrección de varianza en retardo cero permite comparar este periodograma con una referencia flotante.

**Audio:** clics breves sincronizados con cambios de signo; el tren de clics se funde en un tono espectral continuo.

## E11.3 — fMRI, BGRAPPA y radiometría uv

**35:41–36:23 · 42 s · composición tripartita.** Izquierda: patrón de muestreo del espacio-k (muestras adquiridas oscuras, faltantes claras) y reconstrucción plegada para `n_A=2,4,8`. La comparación cuantitativa se realiza con `n_A=2,4,8`; el test de aceptación exacta usa `n_A=2`. Centro: operador real por bloques de `W_R,W_I`, interpolación de filas de k-space mediante un prior gaussiano periódico (GP S1) y comparación de su NMSE frente al zero-fill; debajo, etiquetas GRAPPA/BGRAPPA y MSE publicado. Esta GP es una demostración bayesiana sintética, no una reproducción de BGRAPPA. Derecha: celdas de Voronoi para una geometría Y y una distribución aleatoria; la geometría es S1, mientras `NF=2.7` y `NF=88.4` permanecen como valores reportados y pendientes de localizador primario.

**HUD:**

\[
\begin{bmatrix}f_{eR}\\f_{eI}\end{bmatrix}=
\begin{bmatrix}W_R&-W_I\\W_I&W_R\end{bmatrix}
\begin{bmatrix}f_{kR}\\f_{kI}\end{bmatrix}+
\begin{bmatrix}\eta_R\\\eta_I\end{bmatrix}
\]

**Cifras BGRAPPA del artículo:** GRAPPA mostró MSE de magnitud 114% mayor dentro del cerebro y 51% mayor fuera; MSE de fase 12% y 3% mayor, respectivamente. No se convierte la reconstrucción S1 del fantoma en una reproducción BGRAPPA.

**Narración:**

> En resonancia magnética, saltar líneas del espacio k acelera la adquisición, pero la transformada inversa superpone copias desplazadas de la imagen. El plegamiento es consecuencia exacta del submuestreo periódico. GRAPPA estima líneas omitidas; BGRAPPA incorpora priors bayesianos para modelar la incertidumbre. En el estudio citado, el MSE de magnitud de GRAPPA fue ciento catorce por ciento mayor dentro del cerebro y cincuenta y uno por ciento fuera. La representación real de una matriz compleja separa partes real e imaginaria: no es necesariamente antisimétrica. En radiometría, Voronoi pondera muestras no uniformes del plano uv.

**Audio:** pulso de gradiente MRI al faltar líneas; al llenar el bloque se resuelve en un barrido limpio.

## E11.4 — MIMO-SAR, deconvolución THz y modos OAM

**36:23–37:09 · 46 s · 3 columnas.** Izquierda: pipeline MIMO-SAR `FFT → exp(-jk_1z') → IFFT₂D` y barras logarítmicas para 3 s, 37 s y 50 982 s; las cifras se muestran como valores documentales pendientes de reconciliación con tabla/condiciones del artículo. El volumen y el desacoplamiento de fase del código son S1, no radar medido. Centro: objeto `T,H,Z`, campo difractado por Fresnel y campo tras IFD; `0.3 THz`, `d=10 mm`. El 20%* se marca como caso publicado de la letra T; el render implementa una inversión IFD S1 de campo completo, no el muestreo comprimido del artículo. Derecha: mapa de fase para `ℓ=0,2,−4` en `z=100,110,120 mm`.

**HUD:**

\[
U(x_1,y_1)\propto\iint U(x_0,y_0)
 e^{-\frac{jk}{2d}[(x_1-x_0)^2+(y_1-y_0)^2]}dx_0dy_0
\]

\[
U_{OAM}(r,\phi)=\operatorname{circ}(r/R)e^{j\ell\phi}
\]

**Narración:**

> En MIMO-SAR, una formulación frecuencia–número de onda combina transformadas rápidas y un factor de fase que desacopla rango y rango cruzado. Los tiempos y FLOPs del documento se mostrarán como cifras reportadas, no como mediciones de esta simulación. En terahercios, un campo a cero punto tres THz se difracta tras diez milímetros según el núcleo de Fresnel. La inversión espectral recupera el objeto sintético T, H y Z. Este render utiliza datos completos: el veinte por ciento de muestras es un resultado comprimido de la fuente, no reproducido aquí. Finalmente, examinamos modos OAM helicoidales a cien, ciento diez y ciento veinte milímetros, comparando su evolución de fase.

**Audio:** barrido de eco radar, clic de foco al invertir Fresnel y armónicos de fase que cambian con `ℓ`.

## E11.5 — puente hacia EDPs, metamateriales, estabilidad y grafos

**37:09–37:51 · 42 s · plano general 2×2.** Los resultados aplicados se retiran y quedan cuatro nodos conectados. No se desarrolla la matemática de SC12; solo se prepara la entrada de esos cuatro objetos. La cámara retrocede para dejar aire visual y legibilidad en la frontera exacta.

| Nodo de salida | Objeto matemático que recibe SC12 |
|---|---|
| NLSE | `i ∂t ψ = −(1/2) ∂xx ψ + κ|ψ|²ψ` |
| Drude | `ε(ω)=ε∞−ωp²/(ω²+iγω)` |
| von Neumann | `|G(ξ)|≤1` |
| Grafo dirigido | matriz de adyacencia y operador espectral `F_G(ω)` |

**Narración:**

> Desde el EEG hasta el espacio k y los haces terahertz, Fourier organiza análisis, compresión y reconstrucción. El paso siguiente será distinto: describirá modos de una ecuación evolutiva, analizará la estabilidad numérica, caracterizará una interfaz dispersiva y organizará señales sobre una red dirigida. Quedan cuatro objetos en pantalla: la ecuación de Schrödinger no lineal; la función dieléctrica de Drude; el factor de amplificación de von Neumann en el plano complejo; y un grafo dirigido con su operador espectral. La escena siguiente desarrollará cada uno como problema matemático propio.

**Audio:** cola armónica común; cada nodo aporta una capa tonal distinta y el acorde queda suspendido al corte.

## Diseño visual y producción

- Fondo `#0B101B`; paneles `#111B2B`; marfil `#F8FAFC`; texto secundario `#94A3B8`.
- Coral `#F43F5E` y ámbar `#F59E0B`: aliasing, rejilla gruesa, difracción; cian `#38BDF8` y verde `#10B981`: rejilla refinada, inversión, estimación; violeta `#A78BFA`: bit y OAM.
- Únicamente ecuaciones, unidades, escalas, identificadores y etiquetas breves en pantalla. Narración y SFX son pistas independientes.
- El módulo experimental calcula todos los datos S1. Manim no contiene algoritmos de reconstrucción ni fabrica métricas experimentales dentro de `construct()`.
- Render de máster requerido: `1920×1080`, `60 FPS`, `H.264/yuv420p`, duración exacta `210.0 s`; total `12 600` fotogramas. La revisión humana del MP4 y de la hoja de contacto permanece pendiente hasta disponer de Manim/FFmpeg y ejecutar el render.

## Fuentes y límites de verificación

| Aplicación | Fuente localizada | Estado para esta escena |
|---|---|---|
| ZPFDCNN / SSVEP | Chen et al., *A Zero-Padding Frequency Domain Convolutional Neural Network for SSVEP Classification*, Frontiers in Human Neuroscience (2022), DOI `10.3389/fnhum.2022.815163`. | Se verifican en la tabla del artículo los valores BETA 89.99% / 167.36 bit/min; el resultado 198.64 bit/min se atribuye al conjunto SSMVEP. No se simula ese benchmark. |
| Cuantización de un bit | V. N. Yakimov, *Digital Spectral Analysis by means of the Method of Averaged Modified Periodograms Using Binary-Sign Stochastic Quantization of Signals*, DMM 12(3), 220–229 (2021), DOI `10.21122/2220-9506-2021-12-3-220-229`. | Se usa para el principio de cuantización/eventos; el experimento Welch de este repo es S1. |
| BGRAPPA | Sakitis & Rowe, “A Bayesian Approach to GRAPPA Parallel fMRI Image Reconstruction Increases SNR and Power of Task Detection”, Annals of Applied Statistics 19(2) (2025), DOI `10.1214/24-AOAS1962`; versión preprint fechada 2024. | Los porcentajes de MSE se verifican en la versión aceptada del artículo; el pasaje citado corresponde a imágenes simuladas. No se implementa el método BGRAPPA completo. |
| MIMO-SAR | Gao et al., *Image reconstruction algorithm based on frequency-wavenumber decoupling for three-dimensional MIMO-SAR imaging*, Optics Express 28(2), 2411–2426 (2020), DOI `10.1364/OE.382857`. | Se verifica el método y un prototipo en banda 0.1 THz; los tiempos 3/37/50 982 s y FLOPs del documento no se han reconciliado con una tabla del artículo. |
| THz IFD | *Terahertz image reconstruction based on compressed sensing and inverse Fresnel diffraction*, Optics Express 27, 14725 (2019), DOI `10.1364/OE.27.014725`. | La fuente informa 0.3 THz y 10 mm; su figura de submuestreo documenta el caso de la letra T con 20% de mediciones. No se afirma que el código S1 replique el experimento comprimido ni que 20% se aplique por igual a T/H/Z. |
| NASR / OAM | Feng et al., “The Gridding Method for Image Reconstruction of Nonuniform Aperture Synthesis Radiometers” (2015), DOI `10.1109/LGRS.2014.2335413`, documenta la ponderación por áreas de Voronoi y define NF; no confirma los valores concretos `2.7/88.4`. No se identificó localizador primario inequívoco para OAM EDOF `ℓ=0,2,−4`. | Método de Voronoi localizado; cifras NF y parámetros OAM retenidos como reportados, con auditoría primaria pendiente antes de aprobar el máster. |

## Aceptación

- [x] Experimento SSVEP reproduce los dos espaciamientos de rejilla y localiza máximos en rejilla rellenada.
- [x] El ancho −3 dB se mide en una DTFT densa independiente de `M`.
- [x] Cuantizador dither, Welch de 32 segmentos y suma por eventos son ejecutables.
- [x] Plegamiento por submuestreo en espacio-k coincide numéricamente con la suma de réplicas desplazadas.
- [x] Representación real de la matriz compleja y posterior gaussiano son implementaciones separadas.
- [x] Fresnel/IFD, volumen sintético MIMO-SAR, Voronoi y propagación OAM son experimentos S1.
- [ ] Ruff ejecutado en el entorno del repositorio.
- [ ] Render Manim preview, hoja de contacto y revisión visual humana.
- [ ] Máster 1080p60 con ffprobe confirmando 210.0 s / 12 600 frames.
- [ ] Auditoría de tabla/figura de NASR, OAM y FLOPs/tiempos MIMO-SAR.