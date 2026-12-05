# DFT-STUDIO — Manifiesto de planos V3 y trazabilidad de continuidad

**Fuente narrativa primaria:** `DFT-STUDIO_Guion_Definitivo_v2.pdf` (24 páginas).
**Estado:** reescritura visual y matemática en curso; no autoriza la eliminación de temas ni constituye aprobación de render.

## 1. Auditoría determinista de identificadores

- Identificadores extraídos del cuerpo del PDF: **49**.
- Identificadores esperados por el inventario del cuerpo: **49**.
- Ausentes en extracción: `[]`.
- Extras en extracción: `[]`.
- La portada declara 45; el cuerpo detalla 49 únicos. No reducir a 45.
- El workprint anterior tuvo 50 segmentos porque incluyó un 3.3 sintético adicional, no presente en el PDF v2.

## 2. Regla para la traducción V3

La dirección V3 no significa decorar el mismo dibujo. Cada plano recibe una operación matemática distinta, una entrada progresiva, una representación óptica y una continuidad anterior/siguiente. Los detalles fuente a continuación se preservan desde la extracción PDF; OCR/ligaduras corruptas pueden existir, por lo que el PDF visual sigue siendo autoridad para ecuaciones dudosas.

## Parte 04 — planos 8.4 a 10.4B

## Plano 8.4 — Caso Veri

**Acto:** I — V: Transformada Z, ROC, Polos/Ceros y Filtros (Escena 8)

**Escena:** 8 — Del Círculo Unitario al Plano Z

**Operación matemática central:** MAF en cascada

**Traducción visual V3:** Cada bloque se factoriza en su polo-cero removible en z=1 y ceros sobre círculo unidad; la cascada va excavando muescas. Conservar discrepancia temporal de la fuente si sigue abierta.

**Óptica/cámara V3:** Dolly sobre tres factores MAF; la muesca espectral avanza en cascada.

**Continuidad:** Las muescas espectrales se conectan a calidad de potencia de micro-red.

**Contenido fuente extraído del PDF v2:**

```text
cado del Corpus: FIR MAF en Cascada (Terriche et al., 2022)
 Tipo de plano: Plano z exacto de HMAF (z) + Bode acumulativo de 3 bloques MAF.

 Visualización: HMAF (z) = N1k 1−z
                                         −N
                                 1−z −1
                                       k
                                         : cancelación exacta polo-cero en z = 1 (HMAF (1) = 1) y Nk −1
  ceros en |z| = 1. Demodulación síncrona moviendo armónicos 6h ± 1 a 100, 200, 300 . . . Hz, donde la
  cascada de 3 MAFs (TW = 0.02/2, 0.02/4, 0.02/2 s, suma = 1 ciclo) excava muescas bajo −150 dB.

 En pantalla: [DEMOSTRACIÓN] (Terriche et al., 2022, Ecs. 2021, Figs. 58): HMAF (1) = 1, ROC :
  |z| > 0, muescas en 100k Hz.

 Cámara y Sonido: Split-screen plano z / Bode; tres muescas silenciando armónicos contaminantes.

  Locución: En el 
ltro de media móvil estudiado por Terriche y colaboradores, el polo aparente en z = 1
  se cancela exactamente con el cero en z = 1, dejando ganancia unitaria en continua y polos en el origen. Al
  demodular la señal y encadenar tres bloques MAF que suman un ciclo de red, las muescas se ensanchan por
  debajo de −150 dB, rechazando armónicos e interarmónicos sin lazo PLL.




7. ACTO V: Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)
7.1 Escena 9: Energía, Fusión Nuclear y Máquinas Eléctricas
```

## Plano 9.1 — Calidad de Energía en Micro-Redes Navales (Terriche et al., 2022)

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 9 — Energía, Fusión Nuclear y Máquinas Eléctricas

**Operación matemática central:** Micro-red naval y calidad de potencia

**Traducción visual V3:** La corriente/tensión trifásica se descompone armónicamente; THD y periodicidad se conectan a filtros y MAF. No mostrar datos experimentales sin reproducir.

**Óptica/cámara V3:** Orbit alrededor del vector trifásico; travelling desde forma de onda a THD y filtro.

**Continuidad:** El diagnóstico de fase y polarización lleva a medición óptica de plasma.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Micro-red de buque eléctrico + espectrograma 3D comparativo + curvas de THD.

 Visualización: Propulsores/VFD (8090% de potencia) en barra principal. S-TPAS (oine, auto-
  valores [G2 ] − λ[G1 ] = 0 con SVD adaptando ST-FFT sobre datos Fluke a 5 kHz) y L-TPAS (online,
  dSPACE-1006 a 100 kHz).
 En pantalla: Terriche et al. (2022), Appl. Energy 307, 118151 : Deriva 60 Hz → 64 Hz; respuesta
  transitoria 0.025 s (≈ 1 ciclo vs. 12 ciclos IEC 61000-4-7/30).

 Cámara y Sonido: Dolly-in al espectrograma 3D sin fuga y pan a curva THD; zumbido de 60 → 64 Hz
  resuelto en 25 ms.

  Locución:   En la micro-red de un buque eléctrico, los propulsores y variadores de frecuencia consumen
  entre el ochenta y el noventa por ciento de la potencia e inyectan severa contaminación armónica mientras
  la frecuencia de red oscila violentamente. La norma IEC 61000-4-7 recomienda ventanas de doce ciclos para
  mitigar la fuga, una eternidad ciega ante cargas pulsadas. Terriche y colaboradores resolvieron este dilema
  con dos estrategias en lazo abierto. Para diagnóstico correctivo oine, la solución por autovalores SVD estima
  la frecuencia instantánea y adapta la ventana de la ST-FFT, eliminando la fuga y el efecto picket-fence en
  datos reales muestreados a 5 kHz. Y para monitoreo preventivo en tiempo real sobre dSPACE a 100 kHz, la
  cascada de tres MAFs rastrea derivas de 60 a 64 Hz con una respuesta transitoria de apenas 0.025 segundos.
```

## Plano 9.2 — Fusión Nuclear: Polarimetría MSE en el Tokamak DIII-D (Makowski &

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 9 — Energía, Fusión Nuclear y Máquinas Eléctricas

**Operación matemática central:** MSE en Tokamak

**Traducción visual V3:** La luz polarizada atraviesa el plasma; el ángulo de polarización y los armónicos medidos se relacionan con el campo magnético, sin fabricar geometría experimental.

**Óptica/cámara V3:** Seguimiento de una cuerda de visión del plasma; macro sobre rotación de polarización MSE.

**Continuidad:** La fase vectorial se generaliza a señales multicomponente cuaterniónicas.

**Contenido fuente extraído del PDF v2:**

```text
Victor, 2021)
 Tipo de plano: Sección toroidal del Tokamak DIII-D + espectro de 5 picos PEM + curva γ vs. M .

 Visualización: Moduladores PEM (f1 , f2 ) y PMT a fs = 500 kHz. Ajuste analítico complejo si-
  multáneo de 5 picos (3f2 − f1 , 2f1 , f1 + f2 , 2f2 , 3f1 − f2 ) manteniendo precisión hasta M ≈ 100115
  en disparos 179591 y 179491.

                                                   Página 16

El Espectro y el Plano Complejo (DFT-STUDIO)                                Guion Maestro Consolidado v2



 En pantalla: Makowski & Victor (2021), Rev. Sci. Instrum.: γ = 12 arctan(A2f1 /A2f2 ) − π8 ; fs =
  500 kHz, M = 100 =⇒ fr = 5 kHz (10× sobre lock-in analógico de 500 Hz).

 Cámara y Sonido: Dolly-in al espectro de 5 picos y zoom en 100 ≤ M ≤ 104 ; batida dual resuelta.

  Locución: En el tokamak de fusión DIII-D, medir el per
l de corriente del plasma exige conocer el ángulo de
  inclinación del campo magnético mediante el Efecto Stark Motional. Los moduladores fotoelásticos codi
can
  esa polarización en las componentes 2f1 y 2f2 , pero su respuesta no lineal siembra frecuencias parásitas
  vecinas:  3f2 − f1 , f1 + f2 y 3f1 − f2 . Un ampli
cador lock-in analógico necesita un 
ltro paso bajo de
  500 Hz para separarlas, limitando su respuesta temporal. Makowski y Victor sustituyeron ese hardware por
  la teoría exacta de fuga espectral que demostramos en el Acto II: muestreando el fotomultiplicador a 500 kHz
  y ajustando simultáneamente los cinco picos mediante las expresiones analíticas complejas de la FFT, lograron
  operar con ventanas de apenas 100 puntos, alcanzando una respuesta de 5 kHz diez veces más rápida que
  el sistema analógico.
```

## Plano 9.3B — QFT en Cojinetes, Órbita de Concordia y Esfera de Stokes

**Etiqueta original:** Ampliado

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 9 — Energía, Fusión Nuclear y Máquinas Eléctricas

**Operación matemática central:** QFT y esfera de Stokes

**Traducción visual V3:** Tres componentes ortogonales de vibración/corriente se codifican en cuaterniones según convención explícita; la orientación multicomponente se proyecta sobre esfera de Stokes y se asocia al defecto de rodamiento.

**Óptica/cámara V3:** Orbit 3D de la esfera de Stokes; rotación cuaterniónica con convención fijada.

**Continuidad:** La medición multicomponente pasa a multiplexación óptica FBG.

**Contenido fuente extraído del PDF v2:**

```text
(Egole Rikam et al., 2022)
 Tipo de plano: Split-screen : Órbita de Concordia (iα , iβ ) + Esfera de PoincaréStokes 3D + QPSD
  en H.

 Visualización: Transformada de Concordia H llevando corrientes trifásicas al vector espacial vq (t) =
  iα + iiβ (círculo equilibrado → elipse bajo fallo en f0 ± fϕ ). QFT en eje j produciendo Γxx (f ) =
  S0 + iS3 + jS1 + kS2 , con S3 = 2 Imj {Puv } midiendo polarización circular en la esfera de Stokes.

 En pantalla: Egole Rikam et al. (2022), MSSP 168, 108656 : 20 rpm (fϕ = 3.45 Hz), Welch Hamming
  (fs = 4 kHz, 60 s, banda 54 Hz); r(IS3 , IS0 ) = 0.99991; LDA 94.2% (IS0 ) / 93.8% (IS3 ).

 Cámara y Sonido: Vista cenital de Concordia rotando en 3D hacia los ejes de Stokes; batido elíptico
  modulador.

  Locución: Cuando un rodamiento falla en un motor trifásico, las oscilaciones de par modulan la fase de
  las corrientes creando bandas laterales en f0 ± fϕ . Pero analizar cada fase por separado pierde la geometría
  conjunta, y bajo desequilibrio eléctrico la FFT clásica pierde simetría respecto a Nyquist.   Egole Rikam y
  colaboradores proyectaron las tres fases mediante la transformada de Concordia y aplicaron la Transformada
  Cuaterniónica de Fourier en el álgebra no conmutativa de Hamilton H. La densidad espectral resultante separa
  la potencia total S0 de los parámetros de Stokes sobre la esfera de Poincaré donde S3 mide directamente
  la polarización circular del campo.   Con ventanas Hamming al cincuenta por ciento de solapamiento, los
  indicadores cuaterniónicos alcanzan tasas de clasi
cación del 94.2% y 93.8%.
```

## Plano 9.4 — Generador Sincrónico de 370 MVA con Sensores Ópticos FBG (Dureck et

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 9 — Energía, Fusión Nuclear y Máquinas Eléctricas

**Operación matemática central:** FBG en generador síncrono

**Traducción visual V3:** La deformación/temperatura desplaza la longitud de onda de Bragg; la cámara recorre rejillas y bandas reflejadas en el estator. Distinguir datos publicados y detalles no verificados.

**Óptica/cámara V3:** Travelling axial por el estator; macro de longitud de onda de Bragg y deformación.

**Continuidad:** Las resonancias mecánicas llevan al accionamiento PMSM.

**Contenido fuente extraído del PDF v2:**

```text
al., 2025)
 Tipo de plano: Estator real instrumentado + espectrograma de 21 h + grá
cas radiales Gini.

 Visualización: 4 transductores (`T1T4`, 12 FBGs) en Salto Santiago, Brasil, inmunes a EMI;
  fs = 1000 Hz, 21 h. En la hora 6, transición de generador (310 MW, 80◦ C) a compensador síncrono
  (−5.6 MW, 55◦ C). Ventanas de 50 Hz y 2 Hz alimentan K-means y Gini.

 En pantalla: Dureck et al. (2025), IEEE Sensors Lett.: ∆λB /λB = (1 − ρe )ϵZ + (α + η)∆T ; silueta
  K-means = 0.597.

 Cámara y Sonido: Dolly-in al estator, pan por el espectrograma de 21 h y zoom en burbujas radiales.

                                                   Página 17

El Espectro y el Plano Complejo (DFT-STUDIO)                                 Guion Maestro Consolidado v2




  Locución: En el estator de un generador hidroeléctrico de 370 MVA en Salto Santiago, los sensores elec-
  trónicos sufren campos electromagnéticos extremos; por ello Dureck y colaboradores instalaron doce redes
  de Bragg en 
bra óptica muestreadas a 1000 Hz durante veintiún horas. Sin aplicar 
ltrado previo, calcu-
  laron espectros PSD medianos por minuto en ventanas de 50 Hz inferiores a 60 Hz para aislar armónicos
  eléctricos y de 2 Hz para modos mecánicos. En la sexta hora, cuando la máquina pasa de inyectar 310 MW
  a operar como compensador síncrono en −5.6 MW, K-means y el criterio de Gini separan ambos regímenes
  usando únicamente la 
rma espectral de vibración.
```

## Plano 9.5 — Identi

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 9 — Energía, Fusión Nuclear y Máquinas Eléctricas

**Operación matemática central:** PMSM multirresonante

**Traducción visual V3:** La respuesta del accionamiento se identifica en frecuencia con varias resonancias y restricciones; mostrar respuesta medida/modelada sin fingir datos faltantes.

**Óptica/cámara V3:** Barrido de frecuencia 50 mm; dolly hacia polos/resonancias del accionamiento.

**Continuidad:** El sistema eléctrico abre paso a bioseñales y control.

**Contenido fuente extraído del PDF v2:**

```text
cación Frecuencial No Lineal de Accionamiento Directo PMSM
(uczak, 2021)
 Tipo de plano: Banco PMSM + Bode ZdB con convergencia de optimización NLS.

 Visualización: PMSM de 12 pares de polos (4 masas: 3 resonancias y 3 antirresonancias) excitado
  con chirp de 50 a 500 Hz (819.2 ms, Ts = 100 µs); LevenbergMarquardt restringido a la banda de
  50500 Hz sobre ZdB = 20 log10 |Z|.

 En pantalla: uczak (2021), Energies 14(21):7190 : CTTF 4 masas H1,1 (jω); PWM 10 kHz, kT =
  17.5 Nm/A, encoder 125 000 imp/rev.

 Cámara y Sonido: Pan al Bode y time-lapse de LevenbergMarquardt; chirp ascendente excitando
  3 resonancias; pausa de `2.0 s`.

  Locución:   Identi
car un modelo continuo en Laplace directamente a partir de datos discretos evita la
  distorsión de frecuencias de la transformada bilineal. En este accionamiento directo PMSM de doce pares
  de polos con cuatro masas inerciales, uczak inyectó un chirp lineal plano de 50 a 500 Hz durante 819.2
  milisegundos con muestreo de 100 microsegundos. Al dividir las DFTs de velocidad y par, el cociente por
  encima de los 530 Hz del lazo de corriente se vuelve puro ruido ampli
cado. Acotando la optimización de
  LevenbergMarquardt estrictamente a la banda excitada y expresando el residuo complejo en decibelios Z   dB ,
  el ajuste converge sobre las tres resonancias y tres antirresonancias mecánicas reales.




7.2 Escena 10: Bioseñales, Control Vehicular e Imagen Computacional 2D/3D
```

## Plano 10.1 — Neurotecnología BCI: ZPFDCNN para SSVEP y Zero-Padding (Gao et al.,

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 10 — Bioseñales, Control Vehicular e Imagen Computacional 2D/3D

**Operación matemática central:** EEG–SSVEP y zero-padding

**Traducción visual V3:** Una señal EEG evoca respuestas estacionarias; la rejilla frecuencial se interpola por zero-padding sin afirmar más resolución física; las características entran a la CNN.

**Óptica/cámara V3:** Tracking de la señal EEG; rack focus de espectro interpolado a vector de características SSVEP.

**Continuidad:** La cuantización binaria reduce el coste de PSD.

**Contenido fuente extraído del PDF v2:**

```text
2022)
 Tipo de plano: Corte sagital occipital + matriz espectral 80 × 9 + comparativa sin/con zero-padding.

 Visualización: 9 electrodos occipitales a 250 Hz, latencia 130 ms. Sin zero-padding, 11.6, 11.8, 12.0 Hz
  colapsan por picket-fence ; con zero-padding, la envolvente interpolada separa 40 clases BETA (∆ =
  0.2 Hz) y 35 SSMVEP (∆ = 0.5 Hz).

 En pantalla: Gao et al. (2022), Front. Hum. Neurosci.: BETA (T = 1.0 s): 89.99%, ITR
  167.36 bit/min; SSMVEP (T = 0.7 s): 89.84%, ITR 198.64 bit/min.

 Cámara y Sonido: Pan de los electrodos a la matriz 80 × 9 y zoom en 11.612.0 Hz.




                                                    Página 18

El Espectro y el Plano Complejo (DFT-STUDIO)                                   Guion Maestro Consolidado v2




  Locución: En el Acto II advertimos que el relleno de ceros no aumenta la resolución física de Rayleigh.
  ¾Por qué entonces funciona en esta interfaz cerebro-computador? En el conjunto de datos BETA, cuarenta
  estímulos visuales parpadean entre 8 y 15.8 Hz con apenas 0.2 Hz de separación. Con ventanas cortas de un
  segundo, la DFT sin relleno sufre efecto picket-fence. Al aplicar zero-padding para igualar el paso de grilla con
  la separación de 0.2 Hz y extraer el fundamental más el segundo armónico sobre nueve electrodos occipitales,
  Gao y colaboradores entregaron a una red convolucional una matriz donde la envolvente interpolada distingue
  clases adyacentes, alcanzando 89.99% de precisión y 167.36 bits por minuto.
```

## Plano 10.2 — Hardware Mínimo: Periodogramas de 1 Bit (Yakimov, 2021)

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 10 — Bioseñales, Control Vehicular e Imagen Computacional 2D/3D

**Operación matemática central:** PSD 1-bit estocástico

**Traducción visual V3:** La señal se compara con umbral aleatorio y se convierte en signos; correlaciones binario-signo estiman periodogramas; mostrar la pérdida y recuperación estadística.

**Óptica/cámara V3:** Macro del umbral estocástico; travelling sobre realizaciones binarias hacia PSD estimada.

**Continuidad:** La estadística espectral se aplica a excitación de carretera.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Tren binario ±1 con cruces tZ
                                             i + PSD de 9 tonos sin multiplicadores.

 Visualización: Comparación instantánea de x0 (t) contra ruido auxiliar uniforme ξ(t); integración
  analítica de w(t) reducida a sumas/restas de antiderivadas Hcos (fk , tZ
                                                                         i ) y Hsin (fk , ti ).
                                                                                           Z

                                                                                          2
 En pantalla: Yakimov (2021), Devices Methods Meas.: ŜXX (fk ) = M                     ξmax
                                                                                   PM
                                                                                     m=1 T W (Ak,m + Bk,m ) (solo
                                                                   1                           2      2

  sumas/restas).

 Cámara y Sonido: Tracking por los cruces tZ
                                            i hacia el espectro promediado de 9 tonos limpios.


  Locución: ¾Cuántos bits necesita realmente un analizador de espectro? Yakimov demostró que basta un
  único bit de signo si el umbral de comparación es un ruido auxiliar uniforme ξ(t). Al modelar las conmutaciones
  entre +1 y −1 como eventos discretos e integrar analíticamente las transformadas coseno y seno de la ventana,
  el cálculo de periodogramas modi
cados promediados se reduce a sumas y restas puras de tablas precalculadas,
  prescindiendo de multiplicadores digitales.
```

## Plano 10.3 — Dinámica Vehicular: Carretera IFFT y Suspensiones MR (Qiu & Jet-

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 10 — Bioseñales, Control Vehicular e Imagen Computacional 2D/3D

**Operación matemática central:** Carretera IFFT y suspensión MR

**Traducción visual V3:** Una PSD de rugosidad se transforma por IFFT en perfil espacial/temporal; el cuarto de vehículo responde; corriente controla amortiguador MR y STFT regula el régimen.

**Óptica/cámara V3:** Travelling de perfil de carretera IFFT a masa suspendida; orbit del amortiguador MR.

**Continuidad:** La reconstrucción de campos se traslada a imagen médica e industrial.

**Contenido fuente extraído del PDF v2:**

```text
tanasen, 2026; Wang et al., 2026)
 Tipo de plano: Split-screen : cuarto de vehículo no lineal (IFFT) + mesa vibratoria con amortiguador
  MR (STFT Hamming).

 Visualización: Izquierda: rugosidad sintetizada por IFFT y ajustada por fusión wavelet-PSD.
  Derecha: control frecuencial 2-DOF (ms = 188 kg, mt = 25 kg, fs = 1.64 Hz) en Raspberry Pi
  mediante STFT con actuación restringida a 1 Hz.

 En pantalla: Qiu & Jettanasen (2026) : errores RMS 1.15% no suspendida, −7.39% suspendida;
  Wang et al. (2026), MSSP : mejoras ≥ 31.6% (SMA), 46.3% (SWS), 20.7% (DTD).
 Cámara y Sonido: Vibración grave de eje atenuada suavemente al conmutar la STFT.

  Locución: El mismo marco espectral gobierna el contacto entre el vehículo y el terreno. Qiu y Jettanasen
  reconstruyeron mediante IFFT per
les temporales de carreteras no pavimentadas y ajustaron su densidad
  espectral fusionando rasgos tiempo-frecuencia. A la inversa, Wang y colaboradores utilizaron la STFT con
  ventana Hamming para controlar una suspensión semi-activa magnetorreológica con apenas dos acelerómetros:
  incluso limitando el actuador a un hercio, el controlador frecuencial superó a las estrategias clásicas en al
  menos un 31.6% en aceleración suspendida.




                                                    Página 19

El Espectro y el Plano Complejo (DFT-STUDIO)                              Guion Maestro Consolidado v2
```

## Plano 10.4B — Espacio-k Complejo en fMRI BGRAPPA, MIMO-SAR 3D y

**Etiqueta original:** Ampliado

**Acto:** V — Fronteras Físicas y de Ingeniería (Escenas 9, 10 y 11)

**Escena:** 10 — Bioseñales, Control Vehicular e Imagen Computacional 2D/3D

**Operación matemática central:** Espacio-k: fMRI, MIMO-SAR, FBP

**Traducción visual V3:** El muestreo del espacio-k se deforma y completa; GRAPPA estima líneas faltantes; MIMO-SAR compone números de onda y profundidad; FBP invierte proyecciones.

**Óptica/cámara V3:** Tres tomas consecutivas enlazadas por espacio-k: fMRI, MIMO-SAR y FBP; nunca mosaico.

**Continuidad:** La inversión incompleta conduce al beamstop y al mal condicionamiento CDI.

**Contenido fuente extraído del PDF v2:**

```text
Tomografía FBP
 Tipo de plano: Trilogía espacial 2D/3D con matriz de fase HSV en espacio-k + 
y-through 0.1 THz
  + cortes FBP.

 Visualización: (A) Sakitis & Rowe (2024) : matriz espacio-k (96×96, 8 bobinas, 3.0 T) submuestreada
  nA = 2, 3, 4 reconstruida por BGRAPPA con fase compleja en rueda HSV, elevando detección motora
  (21/28, 19/28, 14/28 vs. 16/28, 12/28, 8/28). (B) Gao et al. (2020) : MIMO-SAR 75110 GHz de-
  sacoplado sin interpolación de Stolt en 3 s vs. 50 982 s de BP. (C) Ren et al. (2019) : FBP en
  microondas (210 GHz) normalizada por PSF en 4 s (0.04 s/corte) a 10 dB SNR.

 Cámara y Sonido: Pan 
uido entre los tres volúmenes; barrido radar fundiéndose en pulso de
  resonancia magnética.

  Locución: En imagen computacional, la transformada de Fourier es el espacio físico de las mediciones. En
  resonancia magnética funcional, Sakitis y Rowe formularon GRAPPA en un marco bayesiano en el espacio-k ,
  detectando hasta el doble de vóxeles activos en la corteza motora frente al método clásico. En terahercios
  a 0.1 THz, Gao y colaboradores desacoplaron frecuencia y número de onda mediante expansión de Taylor y
  FFTs, enfocando escenas tridimensionales en tres segundos donde la retroproyección directa tardaba más de
  catorce horas. Y en microondas de 2 a 10 GHz, Ren, Wang y Burkholder evitaron las singularidades de los
  nulos de antena normalizando una retroproyección rápida por la PSF.
```
