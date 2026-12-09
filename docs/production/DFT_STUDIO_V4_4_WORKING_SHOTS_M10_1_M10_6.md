# Fichas de trabajo V4.4 — Acto V, Escena 10 (M10.1–M10.6)

**Fuente de contraste:** `DFT-STUDIO_Guion_Definitivo_v4_3.pdf`  
**SHA-256:** `5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93`  
**Base de dictamen:** informe NotebookLM M9.1–M12.3 recibido el 9 de diciembre de 2026.  
**Estado:** fichas de trabajo para V4.4; no sustituyen el PDF V4.3 y conservan visibles las referencias no localizadas.

---

## M10.1 — SSVEP, EEG bovino y wavelets de Schrödinger

**Visualización corregida:** mantener el caso SSVEP y explicar que el zero-padding densifica la malla espectral, pero no mejora la resolución de Rayleigh. Separar tres cifras: separación de estímulos, longitud de ventana y resolución física. Para EEG bovino mostrar muestreo a 100 Hz. Sustituir el problema de autovalores de Schrödinger por la ecuación de evolución temporal que genera la wavelet gaussiana.

**Ecuaciones y datos:**
- Gao et al. (2022): (f_s=250\,\mathrm{Hz}), (\tau=130\,\mathrm{ms}), estímulo (12.0\,\mathrm{Hz}), ventanas de 1.0 s y 0.7 s. Las separaciones 0.2/0.5 Hz son (\Delta f_{\mathrm{estímulo}}), no resolución física.
- Rayleigh por ventana: (1/T), esto es 1.0 Hz para 1.0 s y aproximadamente 1.43 Hz para 0.7 s.
- EEG bovino: (f_s=100\,\mathrm{Hz}). Retirar la banda delta 1–3 Hz y la cita Silva et al. (2023) mientras no se localicen.
- Upadhyay et al. (2022): evolución temporal (\partial_t u=(ih/(2m|a|))\partial_x^2u); no presentar (H\psi_k=E_k\psi_k) como ecuación usada por esa fuente.

**Locución propuesta:** «En interfaces cerebro-computadora SSVEP, el zero-padding permite entregar a la red una malla frecuencial más densa alrededor del estímulo de doce hercios, pero no cambia la resolución física impuesta por la duración de la ventana: uno sobre T. Por eso, las separaciones de cero punto dos y cero punto cinco hercios entre estímulos no deben llamarse resolución de Rayleigh. En el caso EEG bovino citado, la adquisición opera a cien hercios. Para la conexión con wavelets, Upadhyay y colaboradores emplean una ecuación de Schrödinger dependiente del tiempo cuya evolución genera el perfil gaussiano; no un problema estacionario de autovalores.»

## M10.2 — Periodogramas promediados de 1 bit con dither

**Visualización corregida:** comparador que produce (y[n]\in\{-1,+1\}), dither uniforme y detección de los instantes de cambio de signo (t_i^Z). A partir de estos eventos, mostrar las transformadas analíticas de la ventana (H_{\cos}) y (H_{\sin}). No mostrar un cálculo indirecto de autocorrelación binaria como método de Yakimov (2021).

**Ecuaciones y datos:** conservar (y[n]=\operatorname{sign}(x[n]+d[n])\), (d[n]\sim U[-A,A]). El método de 2021 calcula los periodogramas directamente con los eventos (t_i^Z) y las funciones (H_{\cos},H_{\sin}). Retirar (R_{yy}[m]) y el tratamiento especial de (m=0), que corresponden al método previo de 2016 según el informe.

**Locución propuesta:** «Yakimov propone estimar el espectro con un comparador de un solo bit y dither uniforme. La salida solo toma los valores menos uno y más uno. En el método de dos mil veintiuno, el periodograma no se obtiene reconstruyendo primero una autocorrelación binaria: se calculan directamente las contribuciones a partir de los instantes discretos de cambio de signo y de las transformadas analíticas seno y coseno de la ventana. Esta distinción evita atribuir al artículo de dos mil veintiuno el procedimiento indirecto de un trabajo anterior.»

## M10.3 — Dinámica vehicular: conversión espacial-temporal y PSD de aceleración

**Visualización corregida:** perfil espacial (q(x)) recorrido a velocidad constante (v), conversión (f=vn), PSD de aceleración y bandas de resonancia de carrocería/rueda con atribución separada por fuente.

**Ecuaciones y datos:**
[
G_q(f)=\frac{G_q(n)}{v},\qquad
P_{aa}(f)=(2\pi f)^4G_q(f)
=(2\pi n)^4v^3G_q(n).
]
Conservar 1.64 Hz como frecuencia de masa suspendida atribuida a Wang et al. (2026). Retirar 10–14 Hz si se atribuye a Wang; el informe localiza en la Fig. 12 de Qiu & Jettanasen aproximadamente 10–15 Hz para la masa no suspendida.

**Locución propuesta:** «Al circular a velocidad constante, una frecuencia espacial (n), medida en ciclos por metro, se convierte en una frecuencia temporal (f=vn). Como la densidad espectral espacial se transforma mediante (G_q(f)=G_q(n)/v), la densidad espectral de aceleración incorpora el factor cúbico de velocidad: (P_{aa}(vn)=(2\pi n)^4v^3G_q(n)). La resonancia de masa suspendida de 1.64 Hz procede del estudio de Wang y colaboradores; la banda aproximada de 10 a 15 Hz para la masa no suspendida debe atribuirse a la figura correspondiente de Qiu y Jettanasen, no mezclarse con la primera fuente.»

## M10.4 — Espacio-k fMRI y tomografía fotoacústica

**Visualización corregida:** adquisición de espacio-k complejo con BGRAPPA y reconstrucción por retroproyección filtrada. Corregir la duración de adquisición y mantener la relación de fase estacionaria de Wang & Burkholder.

**Ecuaciones y datos:**
- Sakitis & Rowe (2024): (n_{TR}=510), (TR=1\,\mathrm{s}), 510 s totales; descartar los primeros 20 s y analizar 490 imágenes.
- Wang & Burkholder (2019): conservar (P=k_z''/k) para la aproximación de fase estacionaria.
- Retirar (TR=3\,\mathrm{s}) y 982 s.

**Locución propuesta:** «En fMRI, BGRAPPA reconstruye información adquirida en el espacio-k complejo. El experimento de Sakitis y Rowe usa quinientas diez repeticiones con un TR de un segundo, para quinientos diez segundos totales; se descartan los primeros veinte segundos y se analizan cuatrocientas noventa imágenes. En la tomografía de difracción, Wang y Burkholder emplean la aproximación de fase estacionaria con el factor (P=k_z''/k).»

## M10.5 — Radar MIMO-SAR 3D y deconvolución en terahercios

**Visualización corregida:** geometría bistática MIMO-SAR con transmisor y receptor separados; mostrar el desacoplamiento de Taylor usado por Gao et al., sin mapeo de Stolt. Para deconvolución THz, representar (l1\text{-}magic) / `l1qc_logbarrier` junto con la integral inversa de Fresnel (IFD), no ADMM.

**Ecuaciones y datos:**
[
\hat{k}_z=
\sqrt{k^2-k_{xt}^2}
+\sqrt{k^2-k_{xr}^2-k_y^2}.
]
Conservar banda 75–110 GHz, centrada cerca de 0.1 THz. Gao et al. (2020) evitan interpolación de Stolt mediante expansión de Taylor y factor de desacoplamiento. Shang et al. (2019): (l1qc\_logbarrier) (`l1-magic`) + IFD, no ADMM. Corregir la autoría del estudio de tomografía de microondas a Q. Wang & R. J. Burkholder (2019).

**Locución propuesta:** «En MIMO-SAR bistático, el número de onda vertical suma las contribuciones geométricas del trayecto transmisor y del trayecto receptor. Gao y colaboradores evitan la interpolación de Stolt mediante una expansión de Taylor y un factor de desacoplamiento, antes de reconstruir sobre la rejilla cartesiana. En deconvolución de terahercios, Shang y colaboradores emplean optimización (l1qc\_logbarrier) e integral inversa de Fresnel; no ADMM. La referencia de tomografía de microondas corresponde a Wang y Burkholder.»

## M10.6 — CDI, RASM, holografía OAM y nanolitografía

**Visualización corregida:** conservar el mal condicionamiento CDI y la nanolitografía con sus cifras. Describir holografía OAM como propagación casi invariante a difracción en profundidad de foco extendida (EDOF), obtenida con lente plana de diseño inverso. Retirar las cifras RASM 70 dB / 0.3 THz mientras no se localicen en el artículo citado.

**Ecuaciones y datos:**
- CDI: conservar (\sim e^{ck_0}) (Barmherzig et al., 2020).
- OAM: profundidad de foco extendida 20 mm, factor 14×; lente plana EDOF de diseño inverso (Lin, Majumder, Lu & Menon, 2025).
- Nanolitografía: 300×300 mm, (f_{\min}=0.35\,\mathrm{mm}^{-1}), (d=2.85\,\mathrm{mm}), 5.3 % (Zhou et al., 2025).
- Retirar RASM 70 dB y 0.3 THz hasta disponer de evidencia primaria.

**Locución propuesta:** «En imagen por difracción coherente, el bloqueo físico de las bajas frecuencias puede hacer que los valores singulares de la matriz de recuperación decaigan exponencialmente con el tamaño del hueco, produciendo un problema severamente mal condicionado. En holografía OAM, Lin y colaboradores no eliminan la difracción: diseñan una lente plana que mantiene la propagación casi invariante dentro de una profundidad de foco extendida de veinte milímetros, catorce veces mayor. Las cifras atribuidas a RASM deben omitirse hasta localizarse en la fuente primaria; la nanolitografía conserva los parámetros experimentales medidos por Zhou y colaboradores.»

---

## Puertas de aceptación M10

1. No volver a llamar resolución física al zero-padding.
2. No atribuir autocorrelación binaria indirecta a Yakimov (2021).
3. Verificar análisis dimensional de la fórmula (v^3).
4. Mantener las métricas fMRI y las fórmulas bistáticas con autoría correcta.
5. No afirmar eliminación total de difracción en OAM ni conservar cifras RASM no localizadas.
6. Las escenas Manim, los previews y la aprobación científica son etapas distintas.
