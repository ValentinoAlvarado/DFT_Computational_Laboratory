# Fichas de trabajo V4.4 — Acto V, Escena 9 (M9.1–M9.6)

**Fuente de contraste:** `DFT-STUDIO_Guion_Definitivo_v4_3.pdf`  
**SHA-256 verificado:** `5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93`  
**Base de dictamen:** informe de NotebookLM recibido el 9 de diciembre de 2026.  
**Estado:** propuesta de corrección editorial; no sustituye todavía el PDF V4.3 ni constituye aprobación científica independiente.

---

## M9.1 — Calidad de energía en micro-redes navales

**Trazabilidad:** conservar Terriche et al. (2022); corregir la atribución del método.

**Visualización corregida:** representar la deriva de 60 a 64 Hz. Separar dos bloques: (i) MPM tradicional, cuya resolución se degrada con baja frecuencia de muestreo; (ii) ST-FFT adaptada mediante autovalores (S-TPAS). Mostrar aparte L-TPAS con tres MAF en cascada. No presentar Matrix Pencil como la solución del artículo.

**Ecuaciones y datos:** (f_s=5\,\mathrm{kHz}) en la prueba experimental; (T_W=0.02\,\mathrm{s}) para el ciclo de 50 Hz. El informe identifica la limitación de MPM tradicional mediante (S_{r,\mathrm{MPM}}=1/(T_s L)) y el intervalo de orden reportado (N/6\leq f_{\max}\leq N/4). Retirar (100\,\mathrm{kHz}) y (0.025\,\mathrm{s}): no están localizados en los pasajes verificados.

**Locución propuesta:** «En una micro-red naval, la deriva de la frecuencia fundamental de sesenta a sesenta y cuatro hercios dificulta la estimación espectral. El método Matrix Pencil tradicional también pierde capacidad de resolución cuando la frecuencia de muestreo es baja; por tanto, no es la solución presentada por Terriche y colaboradores. Su propuesta adapta la ventana de la ST-FFT mediante autovalores en el método S-TPAS y, en L-TPAS, emplea tres filtros MAF en cascada. En la prueba experimental se utiliza un muestreo de cinco kilohercios y una ventana de veinte milisegundos asociada al ciclo de cincuenta hercios.»

## M9.2 — Polarimetría MSE de cinco picos en DIII-D

**Trazabilidad:** Makowski & Victor (2021), DOI `10.1063/5.0043325`.

**Visualización corregida:** cinco líneas espectrales moduladas; ventana rectangular (*top-hat*) y su núcleo sinc. Diferenciar la respuesta de frecuencia del bloque del corte del filtro analógico de *lock-in*. Eliminar la ventana Kaiser.

**Ecuaciones y datos:**
- (f_s=500\,\mathrm{kHz}), (M=100), por tanto (f_r=f_s/M=5\,\mathrm{kHz}).
- Corte del filtro pasabajas analógico del *lock-in*: (500\,\mathrm{Hz}); no es resolución de FFT.
- Componentes: (3f_2-f_1,;2f_1,;f_1+f_2,;2f_2,;3f_1-f_2).
- La expresión simplificada de (gamma) se aplica bajo (I_\pi=0):
  [
  \gamma=\frac12\arctan\!\left(\frac{A_{2f_1}}{A_{2f_2}}\right)-\frac{\pi}{8}.
  ]

**Locución propuesta:** «En el tokamak DIII-D, la polarimetría MSE requiere separar cinco componentes espectrales próximas. Makowski y Victor muestrean a quinientos kilohercios y procesan bloques de cien muestras, cuya respuesta de frecuencia es cinco kilohercios. Los quinientos hercios corresponden al corte del filtro pasabajas analógico del circuito lock-in, no a la resolución de la FFT. El método emplea una ventana rectangular y corrige analíticamente su fuga mediante el núcleo sinc; la expresión simplificada del ángulo de paso requiere que la componente (I_\pi) haya sido eliminada.»

## M9.3 — QFT y parámetros de Stokes en cojinetes trifásicos

**Visualización corregida:** conservar el vector espacial de Concordia (u(t)+iv(t)), la representación QFT y los parámetros de Stokes. Mostrar las bandas laterales (f_0\pm f_b).

**Ecuaciones y datos:**
[
S_0=P_{uu}+P_{vv},\quad S_2=2\operatorname{Re}\{P_{uv}\},\quad
S_3=2\operatorname{Im}\{P_{uv}\}.
]
Con (f_0=50\,\mathrm{Hz}) y (f_b=3.45\,\mathrm{Hz}), las bandas laterales son (46.55\,\mathrm{Hz}) y (53.45\,\mathrm{Hz}), no 54 Hz. Mantener (f_s=4\,\mathrm{kHz}), (T=60\,\mathrm{s}) y exactitud 94.2 %. Retirar AUC 0.98 mientras no exista respaldo primario localizable.

**Locución propuesta:** «Egole Rikam y colaboradores proyectaron las corrientes trifásicas en el vector espacial de Concordia y aplicaron una transformada de Fourier cuaterniónica. La representación espectral permite construir parámetros análogos a los de Stokes a partir de los autospectros y del espectro cruzado. En particular, (S_3) es dos veces la parte imaginaria de (P_{uv}). Para una componente de fallo de tres punto cuarenta y cinco hercios alrededor de una fundamental de cincuenta hercios, las bandas laterales aparecen en cuarenta y seis punto cincuenta y cinco y cincuenta y tres punto cuarenta y cinco hercios. El estudio reporta una exactitud de clasificación del noventa y cuatro punto dos por ciento.»

## M9.4 — Generador de 370 MVA y sensores FBG

**Visualización corregida:** fibra óptica con rejillas de Bragg sobre estator; intervalos de análisis de un minuto. Distinguir el ancho de las sub-bandas del intervalo temporal y de la resolución espectral.

**Ecuaciones y datos:** (370\,\mathrm{MVA}), (f_s=1000\,\mathrm{Hz}), red brasileña de (60\,\mathrm{Hz}). Segmentos de un minuto; sub-bandas de 50 Hz en el intervalo 2–500 Hz y sub-bandas de 2 Hz en 2–21 Hz. Retirar 0.5 s, «resolución de 2 Hz» atribuida a ventana y vibraciones nominales de 50/100 Hz.

**Locución propuesta:** «En el generador sincrónico de trescientos setenta MVA de Salto Santiago, Dureck y colaboradores emplearon sensores ópticos de rejilla de Bragg, muestreados a mil hercios. El sistema opera en una red brasileña de sesenta hercios. El análisis se organiza en segmentos de un minuto y en dos escalas de sub-bandas: cincuenta hercios en el intervalo de dos a quinientos hercios, y dos hercios en el intervalo de dos a veintiún hercios. Estos anchos de sub-banda no deben confundirse con una resolución derivada de ventanas de medio segundo.»

## M9.5 — Identificación frecuencial no lineal en PMSM

**Visualización corregida:** chirp de 50 a 500 Hz y ajuste de (H(i\omega;\theta)); marcar por separado el muestreo, la PWM y el corte del filtro.

**Ecuaciones y datos:** (Delta t=100\,\mu\mathrm{s}Rightarrow f_s=10\,\mathrm{kHz}); bloque (819.2\,\mathrm{ms}); chirp (50\text{–}500\,\mathrm{Hz}); PWM (10\,\mathrm{kHz}); el valor (500\,\mathrm{Hz}) también identifica el corte del filtro de velocidad, no (f_s).

**Locución propuesta:** «Łuczak excitó el accionamiento PMSM con un chirp entre cincuenta y quinientos hercios. Los datos se muestrean cada cien microsegundos, es decir, a diez kilohercios, y se procesan en bloques de ochocientos diecinueve punto dos milisegundos, mientras el controlador PWM opera a diez kilohercios. Los quinientos hercios corresponden al extremo superior de la excitación y al corte del filtro digital de velocidad, no a la frecuencia de muestreo. A partir de la estimación espectral discreta se ajusta un modelo paramétrico continuo (H(i\omega;\theta)) en la banda excitada.»

## M9.6 — Parques eólicos y cavidades RF

**Visualización corregida:** conservar el espectro de potencia eólico con pendiente de Kolmogorov (-5/3) y el plano complejo de la cavidad RF. En la evaluación de residuos deben aparecer ambos polos (r_+\) y (r_-\).

**Ecuaciones y datos:** conservar los parámetros reportados de Wan et al. (2020) y Vaughn (Fermilab). La suma de residuos incluye ambos polos; por la simetría indicada en el informe, puede bastar evaluar la transformada de haz (F_b) en (r_+), explicando esa reducción.

**Locución propuesta:** «En parques eólicos, Wan y colaboradores describen la distribución espectral de potencia mediante una ley de potencia de menos cinco tercios. En cavidades de radiofrecuencia, el cálculo de campos de estela conduce a dos polos complejos (r_+\) y (r_-\), que deben incluirse en la suma de residuos. Bajo la simetría conjugada del problema, la evaluación de la transformada del haz en uno de ellos, (r_+\), permite obtener la contribución correspondiente del otro.»

---

## Puertas de aceptación para M9.1–M9.6

1. Los números deben coincidir con el artículo primario y las unidades deben conservarse.
2. No reintroducir AUC 0.98, Kaiser, 100 kHz, 0.025 s, 0.5 s o 500 Hz como frecuencia de muestreo.
3. La escena Manim solo acredita código fuente; preview, QA visual y aprobación científica son estados distintos.
4. La V4.4 maestra debe incorporar estas fichas antes de regenerar el manifiesto definitivo.
