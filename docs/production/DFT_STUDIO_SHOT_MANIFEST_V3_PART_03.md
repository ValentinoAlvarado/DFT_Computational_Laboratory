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

## Parte 03 — planos 7.2 a 8.3

## Plano 7.2 — Extracción del Contorno Cerrado (5.985 Vértices) y Escala de Píxeles

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Segmentación, contorno exterior y simplificación

**Traducción visual V3:** La máscara se revela como región binaria; el contorno rasterizado se traza desde sus vértices y se simplifica mostrando el desplazamiento geométrico máximo. El raster se desvanece y queda el path vectorial cerrado.

**Óptica/cámara V3:** Macro cenital 85 mm; seguimiento del contorno raster y de la simplificación vectorial.

**Continuidad:** La polilínea cerrada se parametriza por longitud de arco.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Segmentación real (nautilus_single_contour_overlay.png) con lupa geométrica
  de 12×.

 Visualización: El trazo luminoso recorre en sentido antihorario los 5.985 vértices crudos de la máscara
  (L = 7.028, 40 px). La lupa de 12× sobre un tentáculo y sobre el borde dentado ventral exhibe el


                                                    Página 11

El Espectro y el Plano Complejo (DFT-STUDIO)                                      Guion Maestro Consolidado v2



     escalonado discreto de la rejilla de píxeles.

 En pantalla: [DATO DEL USUARIO] Porig = {Pm }5984
                                               m=0 , Morig = 5.985 vértices, P5985 = P0 .

 Cámara y Sonido: Zoom-in rápido al borde escalonado de píxeles y retorno a plano medio; secuencia
  granular 
na.

     Locución: De la máscara segmentada extraemos el contorno exterior cerrado: cinco mil novecientos ochenta
     y cinco vértices recorriendo siete mil veintiocho píxeles de perímetro. Bajo la lupa, la frontera presenta la
     micro-escalera discreta de la rejilla cartesiana, un artefacto de discretización que deberemos regularizar antes
     de diferenciar.
```

## Plano 7.3 — Parametrización por Longitud de Arco y Muestreo Uniforme (N = 4.096 en

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Remuestreo uniforme por longitud de arco

**Traducción visual V3:** Un marcador recorre la frontera con velocidad constante respecto de s. Los 4096 puntos se distribuyen a igual distancia de arco; la cámara acompaña el marcador y la separación permanece constante en la curva.

**Óptica/cámara V3:** Tracking tangencial 35 mm a velocidad uniforme respecto de s.

**Continuidad:** El parámetro intrínseco se compara con el ángulo polar desde un centroide.

**Contenido fuente extraído del PDF v2:**

```text
C)
 Tipo de plano: Mapeo de coordenadas de imagen (u, v) al plano complejo C con paso ∆s = L/4096 =
  1.716 px.

 Visualización: Traslación del origen al centroide de frontera c0 e inversión del eje vertical v hacia el
  eje imaginario +y : z[n] = (u[n] − uc ) + i(vc − v[n]), con 4.096 = 212 muestras equidistantes.

 En pantalla: [DATO DEL USUARIO] N = 4.096 = 212 , ∆s = 1.716 px, |z ′ (s)| = 1.

 Cámara y Sonido: Rotación espacial del eje vertical de píxeles hacia +i Im(z); pulso isócrono con-
  stante.

     Locución: Remuestreamos todo el perímetro en exactamente cuatro mil novecientas... cuatro mil noventa
     y seis muestras equidistantes en longitud de arco, una potencia exacta de dos, con paso constante de 1.716
     píxeles.   Al trasladar el origen al centroide de frontera e invertir el eje vertical de la imagen, la silueta se
     convierte en una señal compleja periódica z[n].
```

## Plano 7.3B — Duelo Paramétrico: Polar r(θ) vs. Longitud de Arco z(s)

**Etiqueta original:** Nuevo

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Ray-casting y fallo de la parametrización polar

**Traducción visual V3:** Desde el centroide de área y después desde el centroide de frontera nacen rayos de ángulo creciente. Cuando un mismo rayo corta varias veces el contorno, se conservan todas las intersecciones y se rompe la hipótesis de una sola r(θ).

**Óptica/cámara V3:** Orbit cenital 50 mm alrededor de cada centroide; foco en rayos de múltiples intersecciones.

**Continuidad:** La multivaluación polar motiva la tangente y la normal definidas sobre s.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Split-screen sincronizado con trazado de rayos en tiempo real (corrección #4).

 Visualización: Izquierda: un rayo desde el centroide barre θ ∈ [0, 2π) sobre la máscara real; al entrar
  en los tentáculos y el margen ventral dentado, el rayo corta la frontera hasta 17 veces simultáneas
  (18.44% de ángulos multivaluados desde c0 , 14.00% desde z̄A ). Derecha: la parametrización por
  longitud de arco z(s) recorre cada concavidad de forma unívoca y a velocidad unitaria. Se descarta
  explícitamente imponer una espiral logarítmica ideal.

 En pantalla: [DATO DEL USUARIO] Multivaluación polar: 18.44% (664/3600 ángulos, máx. 17 cortes)
  desde c0 ; 14.00% desde z̄A .

 Cámara y Sonido: Macro sobre los rayos fracturados en los tentáculos; clics múltiples en la vista
  izquierda frente a pulso uniforme en la derecha.

     Locución: ¾Por qué no describir la silueta en coordenadas polares r(θ)? Al barrer un rayo desde el centroide
     de frontera sobre la máscara real, casi el diecinueve por ciento de los ángulos corta el contorno más de una
     vez hasta diecisiete intersecciones simultáneas a través de los tentáculos. La función r(θ) es multivaluada
     y falla; solo la parametrización compleja por longitud de arco z(s) recorre sin ambigüedad cada pliegue real
     sin imponer espirales ideales inexistentes.




                                                         Página 12

El Espectro y el Plano Complejo (DFT-STUDIO)                                 Guion Maestro Consolidado v2
```

## Plano 7.3C — Marco de Frenet, Regularización de Curvatura y Círculo Osculador

**Etiqueta original:** Nuevo

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Frenet y regularización

**Traducción visual V3:** La tangente se obtiene de z′, la normal por rotación, κ de z′ y z″; el círculo osculador tiene R=1/|κ|. Un macro óptico conserva el radio real.

**Óptica/cámara V3:** Macro tangencial 100 mm; cámara sigue T, N y círculo osculador con radio R=1/|κ| sin escalarlo artificialmente.

**Continuidad:** La derivada geométrica cede a la descomposición espectral de la misma curva.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Tracking diferencial lento con trazo multicapa y peine de curvatura (correcciones
  #2, #3 y #5).

 Visualización: Sobre la curva regularizada (comparando diferencias crudas rasterizadas max |κ| =
  5.22 px−1 frente a suavizado en longitud de arco y corte espectral con p95 |κ| decreciente de 0.369 a
  0.208 px−1 ), una partícula móvil porta el marco de Frenet planar: tangente T(s) en verde esmeralda y
  normal N(s) = iT(s) en magenta. El núcleo de la curva se tiñe con un gradiente divergente exclusivo de
  curvatura κ(s) (azul en concavidades, neutro en tramos rectos, carmín en crestas). El círculo osculador
  (R = 1/|κ|) se mantiene amplio sobre el arco dorsal y se contrae bruscamente en las puntas de los
  tentáculos.
                                                ′                                   ′   ′′
 En pantalla: [DEMOSTRACIÓN] T(s) = |zz ′ (s)
                                           (s)| , N(s) = iT(s), κ(s) =
                                                                       Im(z (s)z (s))
                                                                          |z ′ (s)|3
                                                                                      , R(s) = |κ(s)|
                                                                                                 1
                                                                                                      .

 Cámara y Sonido: Tracking lento siguiendo a z(s) desde la concha dorsal hacia los tentáculos; tono
  grave en círculos osculadores amplios que sube en agudeza al contraerse R(s).

  Locución: Sobre el contorno regularizado para 
ltrar la micro-escalera de píxeles, el marco móvil de Frenet
  revela la anatomía diferencial de la forma. La curvatura con signo κ(s), codi
cada en azul en los valles y
  carmín en las crestas, permanece suave y pequeña a lo largo del arco dorsal de la concha, donde el círculo
  osculador es amplio, y oscila con violencia al recorrer el margen dentado y los extremos de los tentáculos.
```

## Plano 7.4 — Descomosión Espectral FFT (N = 4.096) y Coe

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** DFT compleja completa y coeficientes bilaterales

**Traducción visual V3:** La secuencia compleja se pliega en 4096 raíces; el espectro emerge bin a bin y muestra magnitudes y fases. El índice Nyquist aparece una sola vez en k=−2048; no se impone simetría conjugada a una curva compleja arbitraria.

**Óptica/cámara V3:** Dolly a las raíces de la unidad; rack focus de bins a fase y magnitud.

**Continuidad:** Los pares de coeficientes se convierten en geometría elíptica.

**Contenido fuente extraído del PDF v2:**

```text
cientes Reales Medidos
 Tipo de plano: Cascada FFT de 12 etapas + Espectro bilateral + Rueda de fase HSV exclusiva
  (correcciones #5 y #6).

 Visualización: La secuencia z[n] ∈ C4096 atraviesa 12 etapas Radix-2 (24.576 productos complejos).
  Se muestran los valores reales medidos: |c+1 | = 379.63 px (arg = +49.60◦ ) vs. |c−1 | = 132.81 px
  (arg = −48.61◦ ); |c+2 | = 127.68 vs. |c−2 | = 45.98 px; y la inversión en k = 10 (|c+10 | = 5.97
  vs. |c−10 | = 14.86 px). La fase arg(ck ) se codi
ca en rueda cíclica HSV independiente del mapa de
  curvatura.

 En pantalla: [DATO DEL USUARIO] k = 1 : |c+1 | = 379.63, |c−1 | = 132.81 px;                          k = 2 :
  127.68 vs. 45.98 px; k = 10 : 5.97 vs. 14.86 px.

 Cámara y Sonido: Travelling por las 12 capas de mariposas hacia el espectro bilateral asimétrico.

  Locución: Al aplicar la FFT de doce etapas sobre las cuatro mil noventa y seis muestras reales, comprobamos
  directamente los coe
cientes medidos: en el modo fundamental, la componente positiva alcanza trescientos
  setenta y nueve coma seis píxeles frente a ciento treinta y dos coma ocho de la negativa, mientras que en el
  décimo armónico la amplitud negativa duplica a la positiva. Cada frecuencia tiene su propia fase, representada
  en una rueda cromática cíclica distinta del mapa de curvatura.
```

## Plano 7.4B — Descomposición Elíptica (+k, −k) del Contorno Real

**Etiqueta original:** Nuevo

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Pares ±k y geometría de elipses

**Traducción visual V3:** Cada pareja c₊ₖ,c₋ₖ genera una elipse cuyos semiejes dependen de la suma y diferencia de módulos. La cámara orbita una pareja y cambia la fase para mostrar su orientación sin repetir el mapa espectral del plano anterior.

**Óptica/cámara V3:** Orbit lateral 85 mm alrededor de una elipse; cambio de fase como rotación de la cámara.

**Continuidad:** Las elipses se encadenan en la suma armónica del epiciclo.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Composición cenital translúcida aislando los tres primeros pares de modos reales.

 Visualización: Cada par (+k, −k) para k = 1, 2, 3 dibuja su elipse inclinada propia en el centro y
  luego se encadena cabeza-cola mostrando cómo la elipse k = 1 (semiejes 512.44 y 246.82 px) captura
  la orientación global del Nautilus antes de añadir los detalles del capuchón y los tentáculos.


                                                    Página 13

El Espectro y el Plano Complejo (DFT-STUDIO)                                 Guion Maestro Consolidado v2



 En pantalla: [DEMOSTRACIÓN] zk (t) = ck eikt + c−k e−ikt , semiejes |ck | ± |c−k |.

 Cámara y Sonido: Zoom cenital limpio; tres acordes elípticos superponiéndose por capas.

  Locución:    Agrupando cada frecuencia positiva con su pareja negativa, el par fundamental de nuestra
  máscara real traza una elipse inclinada de quinientos doce por doscientos cuarenta y siete píxeles de semiejes.
  Los pares siguientes deforman esa elipse básica para esculpir la curvatura de la concha y el capuchón.
```

## Plano 7.5B — Epiciclos Multicapa, Halo de Error y Reconstrucción Progresiva

**Etiqueta original:** Ampliado

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Epiciclos y error

**Traducción visual V3:** Los vectores se ordenan por |cₖ| para dibujar; en paralelo, pero no como el mismo orden, una aproximación simétrica |k|≤K controla RMSE/Parseval. La punta deja una estela temporal tenue.

**Óptica/cámara V3:** Tracking de punta con estela temporal; apertura gradual del campo visual.

**Continuidad:** La cadena completa se detiene y deja la silueta real como resultado.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Cadena de epiciclos integrada directamente sobre nautilus_source_original.webp
  + Curva RMSE(K) (corrige la captura previa Screenshot_2026-12-04_234933.png).

 Visualización: Sin cajas 
otantes que colisionen con la curva ni errores de codi
cación en telemetría.
  Un halo secuencial en luminancia creciente codi
ca exclusivamente el error local |z[n] − zK [n]|, distinto
  de curvatura y fase. Secuencia medida: K = 1 (RMSE = 161.28 px), K = 9 (37.80 px), K = 32
  (10.28 px), K = 64 (4.08 px), K = 128 (1.75 px), K = 256 (0.78 px).

 En pantalla: [DATO DEL USUARIO] RMSE(K) =
                                                      qP
                                                          |k|>K |ck | : 161.3 → 37.8 → 10.3 → 4.08 →
                                                                     2

  1.75 → 0.78 px.

 Cámara y Sonido: Tracking cercano sobre la punta trazadora en K = 32, seguido de pull-back hacia
  el encuadre completo en K = 256.

  Locución:   Integrando la cadena de epiciclos directamente sobre la fotografía real y codi
cando el error
  puntual en un halo de luminancia propio, observamos emerger la silueta biológica paso a paso: con nueve
  armónicos el error RMS cae a treinta y siete coma ocho píxeles; con sesenta y cuatro, a cuatro píxeles; con
  doscientos cincuenta y seis modos, el error medio desciende por debajo de un píxel, cumpliendo al milímetro
  la identidad de Parseval.
```

## Plano 7.6 — Pausa Contemplativa de Ciclo Completo y Cierre Epistémico

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Pausa contemplativa 2D

**Traducción visual V3:** La cadena completa recorre un período sin prosa; el foco retrocede y deja visible la frontera 2D y los límites de inferencia.

**Óptica/cámara V3:** Pull-back contemplativo 35 mm; un período completo sin locución ni rótulo.

**Continuidad:** La forma cerrada se transforma en el círculo unitario del plano z.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Recorrido completo n = 0 → 4095 sin cortes + veri
cación de límites 2D.

 Visualización: La cadena de K = 256 completa un ciclo cerrado sobre la fotografía real; al cerrar en
  n = 4095, la fotografía se desvanece quedando el contorno real y la síntesis superpuestos con residuo
  sub-píxel.

 En pantalla: N = 4.096 | Vértices: 5.985 | 1500 × 1024 px | Silueta 2D ✓ | Geometría 3D / cámaras
  ×.

 Cámara y Sonido: Plano sereno 
jo; pausa contemplativa de `5.0 s` en silencio absoluto durante el
  cierre del ciclo.

  Locución: Un ciclo completo resume toda la geometría analítica del Acto III: un organismo real en ciento...
  un millón quinientos treinta y seis mil píxeles, reducido a su frontera bidimensional cerrada, parametrizado
  en longitud de arco y reconstruido con precisión sub-píxel mediante rotaciones complejas ortogonales, sin
  inventar volúmenes ni cámaras internas que la vista plana no contiene.




6. ACTO IV: Transformada Z, ROC, Polos/Ceros y Filtros (Escena 8)
                                                    Página 14

El Espectro y el Plano Complejo (DFT-STUDIO)                                   Guion Maestro Consolidado v2



6.1 Escena 8: Del Círculo Unitario al Plano Z
```

## Plano 8.1 — Mapeo Conforme z = esTs , Transformada Z y Lagunas

**Acto:** I — V: Transformada Z, ROC, Polos/Ceros y Filtros (Escena 8)

**Escena:** 8 — Del Círculo Unitario al Plano Z

**Operación matemática central:** Mapeo s→z y Z bilateral/unilateral

**Traducción visual V3:** Una retícula s se enrolla exponencialmente en z; líneas verticales equivalentes por periodicidad se identifican. Las definiciones bilateral y unilateral se construyen desde la secuencia.

**Óptica/cámara V3:** Roll controlado del plano s hacia z; travelling siguiendo rectas verticales que se identifican por periodicidad.

**Continuidad:** La imagen plegada necesita una ROC para recuperar causalidad y estabilidad.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Deformación topológica 3D del plano s al plano z .

 Visualización: Re(s) < 0 se pliega en |z| < 1; Re(s) = 0 se enrolla en |z| = 1 (DTFT/DFT);
  Re(s) > 0 pasa a |z| > 1.

 En pantalla:
        P∞ [LAGUNA    DEL CORPUSH  FORMULACIÓN ESTÁNDAR] (Syllabus EE-410, Caps. 6, 7, 9):
  X(z) = n=−∞ x[n]z , x[n] = 2πj
                   −n         1
                                 C X(z)z
                                         n−1 dz .


 Cámara y Sonido: Morphing continuo de grilla cartesiana s a coordenadas polares z .

  Locución: Para analizar sistemas lineales discretos extendemos la variable espectral fuera del círculo unitario
  hacia el plano z . Aunque el programa EE-410 enlista la Transformada Z bilateral y unilateral, los artículos
  de investigación del cuaderno no imprimen sus derivaciones básicas, por lo que las señalamos como marco
                                         sTs
  estándar complementario. Bajo z = e          , el semiplano izquierdo estable de Laplace se pliega en el interior
  del disco unitario.
```

## Plano 8.2 — Región de Convergencia (ROC), Causalidad y Estabilidad BIBO

**Acto:** I — V: Transformada Z, ROC, Polos/Ceros y Filtros (Escena 8)

**Escena:** 8 — Del Círculo Unitario al Plano Z

**Operación matemática central:** ROC, causalidad y BIBO

**Traducción visual V3:** Un polo cruza el círculo unidad; aparecen regiones de convergencia exterior, interior y anular. h[n] se reconstruye por lados y se verifica sumabilidad absoluta.

**Óptica/cámara V3:** Macro 85 mm del polo al cruzar |z|=1; orbit de la región ROC exterior/interior/anular.

**Continuidad:** La ROC determina qué respuesta frecuencial es admisible sobre |z|=1.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Super
cie 3D |H(z)| con anillos de ROC y respuesta impulsiva h[n].

 Visualización: Contraste en split-screen : polo en |d1 | = 0.85 < 1 (ROC |z| > 0.85 ⊃ {|z| = 1}, h[n]
  decae) vs. polo en |d1 | = 1.15 > 1 (ROC excluye |z| = 1, h[n] diverge), más un tercer subpanel con
  ROC anular acausal.

 En pantalla: [DEMOSTRACIÓN] Estabilidad BIBO ⇐⇒                |h[n]| < ∞ ⇐⇒ {|z| = 1} ⊂ ROC.
                                                               P
  Causal + estable ⇐⇒ |dk | < 1 ∀k .

 Cámara y Sonido: Órbita de 35◦ siguiendo el polo al cruzar |z| = 1; pausa de `2.0 s` en estabilidad
  marginal.

  Locución: Una expresión racional en z exige especi
car su Región de Convergencia. Un sistema es BIBO
  estable si y solo si la circunferencia unitaria |z| = 1 reside dentro de la ROC; si además es causal, todos sus
  polos deben situarse estrictamente dentro del círculo unitario.
```

## Plano 8.3 — Geometría Polar de Bode, Filtros FIR vs. IIR y Transformada Bilineal

**Acto:** I — V: Transformada Z, ROC, Polos/Ceros y Filtros (Escena 8)

**Escena:** 8 — Del Círculo Unitario al Plano Z

**Operación matemática central:** Polos/ceros, respuesta frecuencial, FIR/IIR

**Traducción visual V3:** Se evalúa H(e^{jΩ}) como cociente de distancias; la cámara sigue Ω por el círculo unitario. Comparar prewarping bilineal IIR con simetría de coeficientes FIR para fase lineal.

**Óptica/cámara V3:** Tracking angular sobre el círculo unidad; rack focus de distancias polo-cero a respuesta en frecuencia.

**Continuidad:** La respuesta de un filtro concreto se verifica en el MAF de corpus.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Vectores sobre |z| = 1 sincronizados con diagramas de Bode.

 Visualización: Evaluación de |H(ejΩ )| como cociente de distancias a ceros y polos. IIR bilineal (s =
   2 1−z −1
  Ts 1+z −1 con warping Ωa = Ts tan(ωd Ts /2)) frente a FIR (polos en z = 0, BIBO estable incondicional,
                             2

  fase lineal).

 Cámara y Sonido: Tracking polar de Ω = 0 a π ; 
ltro pasabajos barrido en tiempo real.

  Locución: Al recorrer el círculo unitario desde cero hasta Nyquist, la magnitud espectral resulta del cociente
  de distancias desde los ceros y los polos. Los 
ltros IIR bilineales logran cortes abruptos con bajo orden a
  costa de warping frecuencial y fase no lineal; los FIR con
nan sus polos en el origen, garantizando estabilidad
  incondicional y fase lineal.




                                                      Página 15

El Espectro y el Plano Complejo (DFT-STUDIO)                                 Guion Maestro Consolidado v2
```
