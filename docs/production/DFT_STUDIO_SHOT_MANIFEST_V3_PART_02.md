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

## Parte 02 — planos 4.2 a 7.1B

## Plano 4.2 — Convergencia en L2 (R) (l.i.m.), Plancherel y Distribuciones S ′ (R)

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 4 — Límite T0 → ∞, Plancherel, Distribuciones y Residuos

**Operación matemática central:** Plancherel y distribuciones

**Traducción visual V3:** La norma temporal y la espectral se conservan. Una señal L² se aproxima por una familia densa; los impulsos aparecen como distribuciones, no como funciones ordinarias.

**Óptica/cámara V3:** Rack focus entre señal temporal y espectro; el encuadre conserva la misma energía mientras la familia densa converge.

**Continuidad:** La representación sobre la recta compleja habilita el contorno.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Escena dual: truncamientos fN (t) = sinc(t)⊮[−N,N ] (t) + emparejamiento dual S ′ (R).

 Visualización: En L2 (R), ∥fˆN −Π∥22 → 0 mediante l.i.m. aunque sinc ∈
                                                                       / L1 (R). En S ′ (R), δ(t) ↔ 1,
  1 ↔ 2πδ(ω) y u(t) ↔ πδ(ω) + PV iω .
                                   1


 En pantalla: [DEMOSTRACIÓN] fˆ(ω) = l. i. m.N →∞ −N f (t)e−iωt dt; |f (t)|2 dt = 2π
                                                   RN                               1
                                                                                        |fˆ(ω)|2 dω .
                                                                    R                 R


 Cámara y Sonido: Pan horizontal desde las oscilaciones de fˆN (ω) hacia la singularidad en ω = 0 de
      1
  PV iω .

                        1
  Locución: Sobre L        la integral converge puntualmente, pero funciones esenciales como el 
ltro ideal sinc(t)
                 2                   1
  pertenecen a L     sin estar en L .    Plancherel extiende la transformada por densidad como límite en media
                                                                2                                 ′
  cuadrática y la vuelve un operador unitario.      Fuera de L , las distribuciones templadas S (R) dan sentido
  riguroso al impulso, la constante y el escalón de Heaviside.




                                                       Página 7

El Espectro y el Plano Complejo (DFT-STUDIO)                                   Guion Maestro Consolidado v2
```

## Plano 4.3 — Extensión al Plano C, Lema de Jordan, Residuos y Límite SEM

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 4 — Límite T0 → ∞, Plancherel, Distribuciones y Residuos

**Operación matemática central:** Contorno complejo y residuos

**Traducción visual V3:** La curva de integración se cierra en el semiplano permitido; los polos aislados se rodean y cada residuo aporta una contribución. Contrastar con el caso que no satisface las hipótesis de contorno.

**Óptica/cámara V3:** Orbit complejo 50 mm sobre el contorno de integración; macro de polo, arco y residuo con corte hacia el caso sin hipótesis suficientes.

**Continuidad:** Del continuo y el contorno se pasa al peine de muestreo.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Super
cie analítica 3D |F (z)| + Contornos CR
                                                             ±
                                                               + Contraejemplo SEM (Wilks et al.,
  2025).

 Visualización: Cierre en semiplano superior (t > 0) o inferior (t < 0); indentación en polos reales
  (P.V. + iπ Res); y fallo del arco γR en dispersión de ondas para tiempos tempranos t < t0 donde la
  suma de residuos no aplica pero la integral real de Fourier sigue siendo exacta.

 En
   P pantalla:        [DEMOSTRACIÓN] Evaluación meromorfa bajo Lema de Jordan:                            f (t)     =
  i Im(zk )>0 Res[fˆ(z)eizt , zk ] (t > 0).

 Cámara y Sonido: Órbita de 45◦ sobre los polos de |F (z)| y pausa contemplativa de `2.5 s`.

                                                          2
  Locución: No confundamos la inversión general en L         (R) con el método de residuos en el plano complejo.
  Este último exige extensión meromorfa y decaimiento en el arco exterior por el Lema de Jordan.           Como
  muestra la expansión en singularidades de ondas dispersadas, si t es demasiado temprano y el arco no se
  anula, la suma de residuos falla mientras la integral sobre la recta real permanece exacta.




4.2 Escena 5: Muestreo Ideal, NyquistShannon y Aliasing
```

## Plano 5.1 — El Peine de Dirac y la Replicación Espectral

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 5 — Muestreo Ideal, NyquistShannon y Aliasing

**Operación matemática central:** Peine de Dirac y réplicas espectrales

**Traducción visual V3:** Un tren de impulsos aparece en tiempo; su separación se convierte en la periodicidad de las réplicas espectrales. La cámara sigue una réplica y descubre que la multiplicación temporal genera convolución en frecuencia.

**Óptica/cámara V3:** Travelling sobre el eje temporal y luego sobre réplicas; cambio de focal sin mosaico.

**Continuidad:** La superposición de réplicas conduce a pérdida de identificabilidad al muestrear.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Dualidad tiempo-frecuencia con tren de impulsos                   δ(t − nTs ).
                                                                               P

 Visualización: Multiplicar x(t) por el peineP  de paso Ts convoluciona X̂(ω) con otro peine de paso
  ωs = 2π/Ts , generando réplicas periódicas T1s k X̂(ω − kωs ).

 En pantalla: [DEMOSTRACIÓN] X̂s (ω) = T1s
                                                   P∞
                                                      k=−∞ X̂(ω − kωs ),           Ts .
                                                                              ωs = 2π

 Cámara y Sonido: Pan horizontal mostrando réplicas k = −1, 0, +1, +2 acercándose al aumentar
  Ts .

  Locución: Al muestrear una señal mediante un peine de Dirac de período Ts , su espectro se convoluciona
  con otro peine en frecuencia de paso recíproco ωs = 2π/Ts . El espectro original se replica periódicamente:
  mientras ωs > 2ωM , las réplicas no se tocan.
```

## Plano 5.2 — Interpolación de WhittakerShannon, Aliasing y Cadena Anti-Alias

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 5 — Muestreo Ideal, NyquistShannon y Aliasing

**Operación matemática central:** Nyquist–Shannon, aliasing y anti-alias

**Traducción visual V3:** Dos tonos fuera de banda producen exactamente las mismas muestras; se superponen sobre una sola secuencia. Después un filtro anti-alias elimina la banda no identificable antes del muestreo y la sinc reconstruye desde muestras equiespaciadas.

**Óptica/cámara V3:** Dolly entre dos tonos indistinguibles sobre muestras; rack focus al filtro anti-alias y reconstrucción sinc.

**Continuidad:** La secuencia recuperada se interpreta como objeto de la DTFT periódica.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Reconstrucción con sinc + pliegue de 7 kHz en 3 kHz a fs = 10 kHz.

 Visualización: Superposición exacta de cos(2π · 7000t) y cos(2π · 3000t) sobre las mismas muestras
  rojas a 10 kHz. Cadena: Sensor → Filtro Analógico Anti-Alias → S&H → ADC → DSP.
                                                                  
 En pantalla: [DEMOSTRACIÓN] x(t) =
                                        P∞
                                           n=−∞   x[n] sinc  t−nTs
                                                               Ts    (fs > 2fM ); 7 kHz @ 10 kHz 7→
  3 kHz.

 Cámara y Sonido: Zoom-in sobre los puntos de muestreo idénticos; tono descendente que rebota
  espectralmente al cruzar fs /2.




                                                    Página 8

El Espectro y el Plano Complejo (DFT-STUDIO)                                    Guion Maestro Consolidado v2




  Locución: Bajo la condición de NyquistShannon, un 
ltro paso bajo ideal reconstruye la señal continua
  mediante una suma de funciones sinc. Si muestreamos por debajo de 2fM , las réplicas se solapan: frecuencias
  distintas como siete y tres kilohercios a diez kilohercios de muestreo generan exactamente los mismos números,
  una pérdida irreversible que solo un 
ltro analógico anti-alias previo al conversor puede evitar.




4.3 Escena 6: DTFT en ℓ2 , DFT Matricial, FFT, Fuga, Zero-Padding y Slepian/DPSS
```

## Plano 6.1 — DTFT en ℓ2 (Z), Cilindro 2π -Periódico y Muestreo hacia la DFT

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 6 — DTFT en ℓ2 , DFT Matricial, FFT, Fuga, Zero-Padding y Slepian/DPSS

**Operación matemática central:** DTFT sobre el toro

**Traducción visual V3:** La frecuencia angular se enrolla en el cilindro 2π-periódico; N puntos uniformes se marcan como raíces de la unidad.

**Óptica/cámara V3:** Orbit alrededor del cilindro frecuencial 2π-periódico; travelling por N raíces uniformes.

**Continuidad:** Las raíces se convierten en filas/columnas de la matriz DFT.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Cilindro 3D desplegado + Círculo unitario T con polígono de fasores (N = 8).

 Visualización: Convergencia uniforme en ℓ1 (Z) vs. norma L2 ([−π, π]) en ℓ2 (Z); muestreo en WNkn =
                                       P −1 k(m−n)
  e−i2πkn/N y demostración poligonal de Nk=0 WN         = N δmn .

 En pantalla: [DEMOSTRACIÓN] X[k] = N
                                        P −1                      1 PN −1         −kn
                                          n=0 x[n]WN , x[n] = N      k=0 X[k]WN .
                                                     kn


 Cámara y Sonido: Match-cut del cilindro al círculo unitario; 8 notas que cierran en silencio si m ̸= n.

                                                                         2
  Locución: En el dominio discreto, la DTFT mapea secuencias de ℓ           (Z) en espectros continuos periódicos
  cada 2π . Al muestrear esa circunferencia en N raíces equiespaciadas de la unidad nace la DFT, cuya inversa
  queda garantizada por una ortogonalidad geométrica elemental: la suma de fasores forma un polígono cerrado
  que se anula siempre, salvo cuando los índices coinciden módulo N .
```

## Plano 6.2 — Matriz de Vandermonde-Fourier WN , Unitariedad de UN y Parseval Discreto

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 6 — DTFT en ℓ2 , DFT Matricial, FFT, Fuga, Zero-Padding y Slepian/DPSS

**Operación matemática central:** Matriz Fourier y unitariedad

**Traducción visual V3:** La matriz actúa sobre un vector de muestras; columnas ortogonales se visualizan como bases que rotan. La normalización 1/√N vuelve unitaria la transformación.

**Óptica/cámara V3:** Óptica ortográfica cenital; la cámara sigue columnas de la matriz y rota con la base unitaria.

**Continuidad:** La estructura matricial se factoriza en mariposas FFT.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Matriz cromática de fase HSV (arg W8kn ) + barra energética (corrección cientí
ca
  #1 de Acto II).

 Visualización: WN no es unitaria (WN
                                     H W = N I ); solo su reescalamiento U = √1 W cumple
                                        N     N                           N   N  N

   N U N = IN .
  UH

 En pantalla: [DEMOSTRACIÓN] WN
                                                                                                   PN −1
                                  N = N IN ,                                 √1 WN     unitaria;
                               HW                                                                                2
                                                                 UN =         N                        n=0 |x[n]|    =
     N −1
     k=0 |X[k]| .
  1 P          2
  N

 Cámara y Sonido: Pan lateral de W8 al colapso diagonal 8I8 .

                                                                                   H
  Locución: Matricialmente, la DFT estándar de ingeniería WN satisface WN WN = N IN , por lo que no es
                                      √
  unitaria hasta reescalarla por 1/ N para obtener UN . Esa rotación unitaria en CN garantiza el teorema de
                                                               2
  Parseval discreto, aunque multiplicarla directamente cuesta N operaciones complejas.
```

## Plano 6.3 — FFT de CooleyTukey (DIT/DIF) y Complejidad O(N log2 N )

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 6 — DTFT en ℓ2 , DFT Matricial, FFT, Fuga, Zero-Padding y Slepian/DPSS

**Operación matemática central:** Factorización Cooley–Tukey

**Traducción visual V3:** La DFT se separa en subproblemas par/impar; las mariposas combinan ramas con factores de giro. Mostrar DIT y DIF como factorizaciones distintas, no un grafo ornamental.

**Óptica/cámara V3:** Tracking a través de una mariposa DIT y retroceso para revelar DIF; no usar mosaico ni diagrama ornamental.

**Continuidad:** La FFT produce un espectro finito que exige ventana y resolución.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Red 3D de mariposas + Grá
ca log-log N 2 vs. N2 log2 N .

 Visualización: Comparación DIT (entrada bit-reversed, multiplicación por WNk previa) vs. DIF
  (entrada natural, resta previa a WNn ). Para N = 220 : 1.10 × 1012 vs. 1.05 × 107 productos.

 En pantalla: [DEMOSTRACIÓN] X[k] = E[k] + WNk O[k], X[k + N/2] = E[k] − WNk O[k] (algoritmo de
  la DFT, no otra transformada).

 Cámara y Sonido: Travelling axial por las tres etapas de mariposas (N = 8).


                                                    Página 9

El Espectro y el Plano Complejo (DFT-STUDIO)                                Guion Maestro Consolidado v2




  Locución: La FFT de Cooley y Tukey anticipada por Gauss en 1805 no es una transformada distinta,
  sino la factorización exacta de la DFT mediante el lema de DanielsonLanczos. Tanto en diezmado en tiempo
                                   k+N/2
  como en frecuencia, la simetría WN       = −WNk reduce el costo de O(N 2 ) a O(N log2 N ), abriendo la puerta
  al cálculo en tiempo real.
```

## Plano 6.4 — Fuga Espectral Exacta vs. Asintótica, Ventanas y Zero-Padding vs. Rayleigh

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 6 — DTFT en ℓ2 , DFT Matricial, FFT, Fuga, Zero-Padding y Slepian/DPSS

**Operación matemática central:** Ventaneo, fuga y resolución

**Traducción visual V3:** La ventana multiplica el registro; su transformada convoluciona el espectro. Zero-padding densifica la evaluación sin alterar la duración observada ni Rayleigh.

**Óptica/cámara V3:** Macro de lóbulos espectrales; cambio de focal para comparar ventana y densificación zero-padding sin alterar Rayleigh.

**Continuidad:** La elección de ventana enlaza con concentración óptima y estimación espectral.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Comparativa paramétrica + Split-screen N vs. M = 4N .

 Visualización: Fuga exacta de Dirichlet (ambos polos ±f1 ) frente a aproximación asintótica sinc cerca
  del pico k ≃ k1 con residuo O(1/k1 ) (Makowski & Victor, 2021). Comparativa de lóbulos laterales
  (Rectangular −13 dB, Hann, Hamming −43 dB, Blackman). Demostración de que el zero-padding
  densi
ca la grilla (∆fM = fs /M ) sin separar dos tonos más cercanos que ∆fRayleigh = 1/(N Ts ).

 En pantalla: [DEMOSTRACIÓN] ∆ffísica = N1Ts (invariante) vs. ∆fgrilla = M1Ts ; residuo O(1/k1 ).

 Cámara y Sonido: Zoom-in en k1 deslizando α1 ∈ [0, 0.5]; velo espectral atenuado por Hamming.

  Locución:    Truncar una sinusoide en M muestras convoluciona su espectro con un núcleo de Dirichlet.
  Cuando la frecuencia cae entre bins, la fórmula exacta de Dirichlet y su aproximación asintótica en sinc
  con error O(1/k1 ) derraman energía a todo el espectro. Y aunque el zero-padding densi
ca la grilla sobre
  la misma DTFT para localizar mejor un pico aislado, jamás supera el límite físico de Rayleigh 1/(N Ts ).
```

## Plano 6.5 — Convolución Circular vs. Lineal (OLA/OLS) y Slepian / DPSS / Multitaper

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 6 — DTFT en ℓ2 , DFT Matricial, FFT, Fuga, Zero-Padding y Slepian/DPSS

**Operación matemática central:** Convolución y DPSS/Multitaper

**Traducción visual V3:** El alias circular de una convolución se desplaza fuera del intervalo con OLA/OLS; el operador de concentración se diagonaliza y separa autovalores DPSS; los tapers generan estimaciones ponderadas.

**Óptica/cámara V3:** Tracking del solapamiento circular; la cámara se desplaza al intervalo lineal OLA/OLS y luego recorre autovectores DPSS.

**Continuidad:** La secuencia discreta se convierte ahora en frontera geométrica real.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Toro 3D desdoblándose + Escalera de autovalores DPSS (N = 1000, W = 1/8).

 Visualización: Relleno N ≥ N1 + N2 − 1 desdoblando el toro circular en convolución lineal
  (OLA/OLS). A la derecha, matriz prolata Tn,m = sin(2πW          (n−m))
                                                              π(n−m)     : para N = 1000, W = 1/8
  (2N W = 250), 244 autovalores están en [0.999, 1), 744 en (0, 0.001] y solo 12 en (0.001, 0.999) (Karnik
  et al., 2021). Apilamiento Multitaper de Thomson reduciendo varianza en factor 1/K .

 En pantalla: [DEMOSTRACIÓN] #{k : ϵ < λk < 1 − ϵ} = O(log(N W ) log 1ϵ );                          P̂MT (f ) =
  1 PK−1 P               −i2πf n |2 .
  K  k=0 |  n x[n]vk [n]e

 Cámara y Sonido: Zoom-in en la transición 240 ≤ k ≤ 260 y pausa contemplativa de `3.0 s`.

  Locución: En la DFT, multiplicar espectros convoluciona sobre un círculo; para obtener convolución lineal
  exacta o procesar por bloques con OverlapAdd y OverlapSave, debemos rellenar hasta N1 + N2 − 1. Y en
  el límite de concentración tiempo-frecuencia, las secuencias DPSS de Slepian revelan una meseta abrupta de
  2N W autovalores cerca de uno con apenas una docena en transición, permitiendo al estimador Multitaper de
  Thomson reducir la varianza espectral en un factor 1/K .




5. ACTO III: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-
   ada)
5.1 Escena 7: Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos




                                                   Página 10

El Espectro y el Plano Complejo (DFT-STUDIO)                                  Guion Maestro Consolidado v2
```

## Plano 7.1 — La Fotografía Real y la Frontera Epistémica del Modelo 2D

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Fotografía primaria y frontera epistémica 2D

**Traducción visual V3:** La fotografía real entra desde negro sin recorte estilizado. La cámara permanece en el marco de 1500×1024; la frontera aparece superpuesta en sus coordenadas originales y la anatomía no observable queda fuera del modelo.

**Óptica/cámara V3:** Plano frontal fijo 50 mm sobre raster completo; path se revela en coordenadas fuente.

**Continuidad:** La frontera visible se convierte en máscara y contorno vectorial sin inventar volumen.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Imagen fotográ
ca real primaria (nautilus_source_original.webp) calibrada sobre
  retícula de píxeles.

 Visualización: Aparece la fotografía real sin alteraciones (1500 × 1024 px), con coordenadas 0 ≤
  u ≤ 1499 y 0 ≤ v ≤ 1023. Se distingue la anatomía visible (concha exterior dorsal bandada, margen
  ventral dentado, capuchón moteado, ojo y tentáculos) de la profundidad 3D, septos y cámaras internas
  no observables.

 En pantalla: [DATO DEL USUARIO] nautilus_source_original.webp (1500 × 1024 px); objeto ex-
  traído: Γ ⊂ R2 (̸= 3D, ̸= cámaras internas).

 Cámara y Sonido: Plano cenital ortogonal; dolly-in lento de 1.0× → 1.35× y rotación isométrica
  breve de 15◦ aplanando el plano de proyección; pausa de `2.0 s`.

  Locución: Frente a esta fotografía real de mil quinientos por mil veinticuatro píxeles de un Nautilus vivo,
  
jamos primero nuestra frontera epistémica. No modelamos el volumen tridimensional ni las cámaras internas
  ocultas tras la concha calcárea. Nuestro objeto matemático es exclusivamente la silueta bidimensional exterior
  visible: una frontera cerrada con arco dorsal liso, borde ventral dentado, capuchón y tentáculos extendidos.
```

## Plano 7.1B — Atlas Descriptivo 2D: Centroide de Frontera vs. Área y Tensores

**Etiqueta original:** Nuevo

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Centroides y tensores

**Traducción visual V3:** El centroide de área emerge desde la máscara y el de frontera desde el contorno ponderado por arco. Los tensores de segundo momento generan ejes principales diferentes.

**Óptica/cámara V3:** Cenital 85 mm sobre máscara y contorno; tilt hacia ejes principales de los tensores de área y frontera.

**Continuidad:** Las diferencias entre puntos de referencia motivan la parametrización intrínseca.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo    de plano:       Lámina de geometría descriptiva                           sobre    la    máscara      real
  nautilus_single_component_mask.png (corrección #1).
 Visualización: Sobre la fotografía atenuada al 25%, se trazan: (1) caja delimitadora y envolvente
  convexo translúcido en azul cuanti
cando las concavidades intertentaculares; (2) el centroide de frontera
  ponderado por longitud de arco c0 = (563.20, 622.04) px (en cian) frente al centroide del área z̄A =
  (801.73, 563.15) px (en ámbar), separados por 245.70 px; (3) los ejes principales de la covarianza de
  frontera (−177.12◦ ) frente a los de momentos de inercia del área (−166.33◦ ), mostrando la divergencia
  de 10.79◦ .

 En pantalla: [DATO DEL USUARIO] A = 492 381 px2 , L = 7.028, 40 px; ∥z̄Γ − z̄A ∥ = 245.70 px;
  ∆θejes = 10.79◦ .

 Cámara y Sonido: Pan lento recorriendo el envolvente convexo y haciendo zoom sobre el vector que
  une ambos centroides; tono doble marcando la separación geométrica.

  Locución: En geometría descriptiva, ni siquiera el centro ni los ejes principales son únicos.     El centroide
  de la frontera ponderado por longitud de arco cae hacia la izquierda, atraído por el enorme perímetro de los
  tentáculos; el centroide del área se ancla en la masa de la concha, a casi doscientos cuarenta y seis píxeles de
  distancia. Del mismo modo, la matriz de covarianza de la frontera di
ere en casi once grados del tensor de
  inercia del área.
```
