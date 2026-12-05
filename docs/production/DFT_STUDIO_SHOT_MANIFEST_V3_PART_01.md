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

## Parte 01 — planos 1.1 a 4.1

## Plano 1.1 — El Problema del Calor y la Intuición Espectral

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 1 — Fourier 1807/1822, Series, Dirichlet y Gibbs

**Operación matemática central:** PDE de difusión → modos propios

**Traducción visual V3:** Desde negro aparece una barra térmica parametrizada por x. La condición inicial se suaviza y se descompone en tres modos; cada modo se extingue con una tasa proporcional a n². El foco abandona los armónicos altos y queda sobre el fundamental.

**Óptica/cámara V3:** Dolly longitudinal con macro de gradiente; lente equivalente 50 mm; seguimiento del modo n=3 hasta su decaimiento.

**Continuidad:** La forma del modo fundamental se aplana en una onda periódica para introducir las bases trigonométricas.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Simulación térmica 3D de barra unidimensional + descomposición modal en paralelo.



                                                  Página 3

El Espectro y el Plano Complejo (DFT-STUDIO)                                   Guion Maestro Consolidado v2



 Visualización: Barra 
nita [0, L] con per
l escalonado u(x, 0) = T0 rect y gradiente térmico con-
                                                   2
  tinuo. Al avanzar t > 0, los modos altos e−(nπ/L) αt decaen cuadráticamente rápido dejando el modo
  fundamental.
                                                                          ∂u                ∂2u
 En pantalla:        [LAGUNA DEL CORPUS  MARCO CLÁSICO]                         =     α       ;       u(x, t)    =
                                                                          ∂t                ∂x2
                       nπ 2
                    e−( L ) αt .
  P∞          nπx
                  
   n=1 Bn sin L

 Cámara y Sonido: Dolly-in lento hacia el centro de la barra y tilt ascendente sobre los tres primeros
  armónicos; acorde inicial rico que se 
ltra hacia una fundamental pura.

  Locución: En 1807, Joseph Fourier propuso una idea que escandalizó a Lagrange y Laplace: para resolver
  cómo 
uye el calor en una barra metálica, cualquier per
l de temperatura puede escribirse como una suma de
  ondas sinusoidales puras. Cada modo espacial decae exponencialmente según el cuadrado de su frecuencia:
  las aristas bruscas se suavizan al instante, revelando que el dominio de las frecuencias desacopla la ecuación
  diferencial en modos independientes.
```

## Plano 1.2 — Serie Trigonométrica vs. Serie Compleja

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 1 — Fourier 1807/1822, Series, Dirichlet y Gibbs

**Operación matemática central:** Euler → representación compleja de Fourier

**Traducción visual V3:** La onda real no se duplica en un mosaico: se descompone en dos rotaciones contrarias dentro de un único plano complejo. Un giro de cámara proyecta la suma sobre el eje real; la identidad de Euler se escribe término a término.

**Óptica/cámara V3:** Orbit corto 35 mm alrededor de los fasores; tilt que proyecta la suma sobre el eje real.

**Continuidad:** Los pares conjugados se acercan al salto de la onda y preparan el análisis de convergencia.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Vista simultánea (split-screen ) sincronizada por correspondencia geométrica.

 Visualización: Izquierda: f (t) = a0 /2+ ∞      n=1 [an cos(nω0 t)+bn sin(nω0 t)]. Derecha: pares de fasores
                                               P
  contrarrotatorios en C, cn e inω 0 t (cian, +n) y c−n e−inω0 t (ámbar, −n), cuya suma cancela las partes
  imaginarias cuando f (t) ∈ R (c−n = cn ).

 En pantalla: [MODELO] f (t) = ∞                 inω0 t , c = 1           −inω0 t dt, ω = 2π .
                                       P                          R
                                         n=−∞ cn e          n  T0 T0 f (t)e             0  T0

 Cámara y Sonido: Plano cenital sobre los dos vectores en C proyectando su sombra real; dos tonos
  en fase opuesta cancelando su batida lateral.

  Locución: Para pasar de la trigonometría al plano complejo usamos la fórmula de Euler. Cada coseno y
  seno reales se desdoblan en dos rotaciones circulares opuestas: una frecuencia positiva en sentido antihorario
  y una negativa en sentido horario. Cuando la señal es real, sus partes imaginarias se aniquilan exactamente
  porque los coe
cientes forman pares conjugados, c−n = cn . Cuando pasemos a curvas en dos dimensiones,
  esa simetría se romperá.
```

## Plano 1.3 — Criterio Su

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 1 — Fourier 1807/1822, Series, Dirichlet y Gibbs

**Operación matemática central:** Sumas parciales → límite de Gibbs

**Traducción visual V3:** El salto se fija en el centro del encuadre. Las sumas parciales aumentan en órdenes discretos; los lóbulos se estrechan y el sobrepico permanece. Una macro sigue el punto de máximo overshoot y hace aparecer la constante de Gibbs.

**Óptica/cámara V3:** Macro 100 mm centrado en el salto; rack focus de la suma parcial al máximo de Gibbs.

**Continuidad:** La anchura del error se colapsa en una norma para separar convergencia L² y uniforme.

**Contenido fuente extraído del PDF v2:**

```text
ciente de Dirichlet y Fenómeno de Gibbs
 Tipo de plano: Acercamiento sobre onda cuadrada periódica con zoom al salto t0 = 0.

 Visualización: Sumas parciales SN (t) (N = 1, 5, 25, 100) convergiendo al punto medio 12 [f (0+ ) +
  f (0− )] = 0, mientras los lóbulos laterales se comprimen sin bajar del 8.95% del salto total.
                                                                      −
                                                          f (t+
 En pantalla: [DEMOSTRACIÓN] limN →∞ SN (t0 ) =              0 )+f (t0 )
                                                                                                   Rπ
                                                                 2        ; sobrepico asintótico π1 0 sinu u du − 12 ≈
  0.08949 (8.95%).

 Cámara y Sonido: Zoom-in de 10× sobre la discontinuidad en t0 = 0; clic impulsivo suave seguido
  de un tono constante que no disminuye al crecer N .




                                                    Página 4

El Espectro y el Plano Complejo (DFT-STUDIO)                                   Guion Maestro Consolidado v2




  Locución: Bajo las condiciones su
cientes de Dirichlet, la serie converge puntualmente en los tramos suaves
  y al punto medio exacto en cada salto.      Sin embargo, cerca de una discontinuidad, las sumas parciales no
  convergen uniformemente: emerge el fenómeno de Gibbs, un sobrepico persistente cercano al nueve por ciento
  del salto cuya anchura se estrecha al aumentar el número de armónicos, pero cuya altura jamás desaparece.
```

## Plano 1.4B — Anatomía Analítica de Gibbs Separada de la Geometría Diferencial

**Etiqueta original:** Nuevo

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 1 — Fourier 1807/1822, Series, Dirichlet y Gibbs

**Operación matemática central:** Convergencia L² frente a L∞ y regularidad diferencial

**Traducción visual V3:** La energía residual L² cae hacia cero mientras el sobrepico uniforme persiste. No se dibuja círculo osculador sobre un salto: una segunda curva suave y regular se construye después para mostrar que la curvatura exige regularidad distinta.

**Óptica/cámara V3:** Macro fijo 85 mm sobre el residuo L²; pull-back para revelar el salto uniforme separado de la curva C².

**Continuidad:** El error cuadrático se transforma en vector residual dentro del espacio funcional.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Macro analítico de 12× sobre SN (t) vs. curva suave de prueba (corrección explícita
  #3).

 Visualización: En el panel izquierdo, la pendiente en el salto SN   ′ (0) ∝ N crece sin cota mientras la

  energía residual ∥f − SN ∥22 → 0 (convergencia en L2 , fallo en L∞ ). En el panel derecho, separado me-
  diante frontera visual clara, se aclara que las herramientas de geometría diferencial (círculo osculador)
  pertenecen exclusivamente a curvas regulares diferenciables y no deben confundirse con el sobrepico
  de Gibbs de funciones discontinuas.

 En pantalla: [DEMOSTRACIÓN] ∥f − SN ∥L2 → 0 vs. ∥f − SN ∥L∞ ̸→ 0 (Gibbs: convergencia funcional)
  ̸= Curvatura diferencial (requiere C 2 ).

 Cámara y Sonido: Macro 
jo de alta precisión en t0 = 0; silencio analítico breve subrayando la
  distinción entre convergencia en norma y diferenciabilidad clásica.

 Transición: La barra vertical del error en L2 se expande en los ejes ortogonales de un espacio de
  Hilbert.

  Locución: Debemos trazar aquí una frontera conceptual estricta. El sobrepico de Gibbs es un fenómeno de
                                                        2                          ∞
  convergencia funcional entre la norma cuadrática L        y la norma uniforme L      en señales con saltos; no debe
                                                                                                 2
  confundirse con la geometría diferencial de círculos osculadores, que exige regularidad C . Es precisamente
                                 2
  el paso al espacio de Hilbert L    lo que resuelve de raíz el signi
cado de la convergencia de Fourier.




3.2 Escena 2: Espacios de Hilbert L1 vs. L2 , Proyección Ortogonal, Bessel y Parseval
```

## Plano 2.1 — L1 (R) vs. L2 (R) y Producto Interno

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 2 — Espacios de Hilbert L1 vs. L2 , Proyección Ortogonal, Bessel y Parseval

**Operación matemática central:** Espacios L¹/L² y producto interno

**Traducción visual V3:** Una familia de funciones se compara bajo las normas L¹ y L²; las contribuciones de cola cambian el valor de la norma. El producto interno aparece como área de superposición entre dos funciones, no como una tarjeta de fórmulas.

**Óptica/cámara V3:** Óptica ortográfica 50 mm; desplazamiento transversal entre perfiles y superficies de norma.

**Continuidad:** El producto interno define el ángulo que hace posible la proyección ortogonal.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Diagrama comparativo de normas + Geometría del producto interno ⟨f, g⟩.

 Visualización: Contraste visual entre integrabilidad absoluta (L1 , área bajo |f |) y energía 
nita (L2 ,
  área bajo |f |2 ), mostrando sinc(t) ∈ L2 (R) \ L1 (R) y la ortogonalidad ⟨einω0 t , eimω0 t ⟩ = T0 δnm .

 En pantalla: [MODELO] ⟨f, g⟩ = a f (t)g(t) dt, ∥f ∥2 = ⟨f, f ⟩.
                                      Rb                      p

 Cámara y Sonido: Pan suave de las barras de integrabilidad hacia el plano complejo ortogonal; dos
  notas ortogonales sin batida.

  Locución: Para dotar de geometría al análisis de Fourier distinguimos entre las funciones absolutamente
                  1                                                    2       2
  integrables de L    y las de energía 
nita del espacio de Hilbert L . En L , la integral del producto de una
  función por el conjugado de otra de
ne un producto interno: las exponenciales complejas actúan como ejes
  mutuamente perpendiculares.
```

## Plano 2.2 — Proyección Ortogonal Óptima en el Subespacio VN

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 2 — Espacios de Hilbert L1 vs. L2 , Proyección Ortogonal, Bessel y Parseval

**Operación matemática central:** Teorema de proyección ortogonal

**Traducción visual V3:** Una señal f se descompone en su proyección sobre V y un residuo perpendicular. La cámara avanza sobre el vector residuo y gira hasta mostrar el ángulo recto; la identidad pitagórica se revela después de la construcción.

**Óptica/cámara V3:** Dolly sobre el vector de error; orbit de 90° hasta la perpendicularidad de la proyección.

**Continuidad:** El residuo ortogonal se convierte en energía no capturada por la base.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Geometría vectorial 3D: vector f , subespacio VN y vector error f − fN ⊥ VN .


                                                      Página 5

El Espectro y el Plano Complejo (DFT-STUDIO)                                 Guion Maestro Consolidado v2



 Visualización: El vector error f − |n|≤N αn ϕn alcanza su longitud mínima exactamente cuando cae
                                    P
  perpendicularmente sobre VN , 
jando αn = cn = ⟨f, ϕn ⟩.

 En pantalla: [DEMOSTRACIÓN] minαn ∥f − αn ϕn ∥22 ⇐⇒ ⟨f − fN , ϕk ⟩ = 0 ⇐⇒ αn = cn .
                                            P

 Cámara y Sonido: Órbita de 30◦ alrededor del vector residual mostrando el ángulo recto de 90◦ ; clic
  limpio al alcanzar la ortogonalidad.

  Locución: La fórmula de los coe
cientes de Fourier no es una receta arbitraria: es la proyección ortogonal
              2
  óptima en L . El error cuadrático medio alcanza su mínimo absoluto únicamente cuando el vector residual
  es perpendicular a todo el subespacio generado por los armónicos elegidos.
```

## Plano 2.3 — Desigualdad de Bessel, Completitud e Identidad de Parseval

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 2 — Espacios de Hilbert L1 vs. L2 , Proyección Ortogonal, Bessel y Parseval

**Operación matemática central:** Completitud y energía

**Traducción visual V3:** Los coeficientes aparecen uno a uno; la norma parcial crece y el residuo cae hasta la identidad de Parseval. La cámara recorre el espacio de coeficientes como una trayectoria, no como barras.

**Óptica/cámara V3:** Tracking de coeficientes individuales; pull-back desde la suma parcial hasta la identidad de energía.

**Continuidad:** La base real se abre en dos direcciones complejas conjugadas.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano:         Barra energética dual tiempo-frecuencia con teorema de Pitágoras in
nito-
  dimensional.

 Visualización: La suma parcial N     −N |cn | asciende monótonamente acotada por ∥f ∥2 (Bessel) hasta
                                               2                                        2
                                    P
  igualarla al ser la base completa (Parseval / RieszFischer).

 En pantalla: [DEMOSTRACIÓN] ∞
                                                                                      P∞
                                      n=−∞ |cn | ≤ ∥f ∥2 (Bessel); T0 T0 |f (t)| dt =  n=−∞ |cn | (Par-
                                                 2      2          1            2                2
                                    P                                R

  seval).

 Cámara y Sonido: Plano frontal sincronizado con pausa contemplativa de `2.0 s` al igualarse ambas
  barras de energía.

  Locución: Del teorema de Pitágoras en este espacio nace la desigualdad de Bessel: la suma de las energías
                                                                                                                    2
  de los coe
cientes nunca supera la energía total de la señal. Y como la base exponencial es completa en L ,
  esa desigualdad se convierte en igualdad exacta: la identidad de Parseval. Cambiar del tiempo a la frecuencia
  es una rotación rígida que conserva la energía.




3.3 Escena 3: Geometría de los Epiciclos en el Plano Complejo
```

## Plano 3.1 — Anatomía del Fasor ck eikω0 t y Cadena Articulada

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 3 — Geometría de los Epiciclos en el Plano Complejo

**Operación matemática central:** Simetría conjugada de frecuencias ±k

**Traducción visual V3:** Dos fasores de igual módulo y frecuencia opuesta giran en el plano complejo. Sus componentes imaginarias se cancelan punto a punto y la suma queda confinada al eje real; la simetría se expresa como c₋ₖ=conj(cₖ).

**Óptica/cámara V3:** Orbit antihorario/horario 50 mm; cámara fija al origen complejo y seguimiento de la cancelación.

**Continuidad:** Al romper la simetría de amplitud se obtiene la curva elíptica del plano siguiente.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Plano complejo con epiciclos encadenados cabeza-cola.

 Visualización: Vectorespordenados por radio |ck | decreciente, con transparencia inversamente pro-
  porcional al orden (0.65/ |k| + 1) y código cian (+k ) / ámbar (−k ).

 En pantalla: [MODELO] zK (t) = c0 + K            ikω0 t + c e−ikω0 t .
                                        P                             
                                          k=1 ck e           −k

 Cámara y Sonido: Tracking cercano sobre la articulación de los tres primeros brazos; pulsos armóni-
  cos por cada circunferencia activada.

                                                                         ikω0 t
  Locución: Si sumamos en el plano complejo términos de la forma ck e            , cada coe
ciente 
ja el radio |ck |
  y la fase inicial arg(ck ) de un brazo rotatorio. Al encadenar cada nuevo círculo en la punta del anterior, la
  suma de Fourier cobra vida como una máquina cinemática de epiciclos.
```

## Plano 3.2 — Asimetría entre +k y −k para Dibujar Curvas Cerradas en C

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 3 — Geometría de los Epiciclos en el Plano Complejo

**Operación matemática central:** Asimetría espectral → epiciclos y curva cerrada

**Traducción visual V3:** Los módulos |c₊ₖ| y |c₋ₖ| dejan de coincidir. La suma produce una elipse; luego varios radios se articulan cabeza-cola y la punta deja una estela fina que cierra una curva compleja.

**Óptica/cámara V3:** Tracking de la punta epicíclica 35 mm; pull-back continuo al cierre de la curva.

**Continuidad:** El parámetro periódico se estira hacia el límite continuo de Fourier.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Vista simultánea: eje real 1D vs. trayectoria cerrada 2D en C.


                                                     Página 6

El Espectro y el Plano Complejo (DFT-STUDIO)                                    Guion Maestro Consolidado v2



 Visualización: Cuando |c+k | =     ̸ |c−k |, cada par (+k, −k) genera una elipse inclinada de semiejes
  |ck | ± |c−k |, permitiendo curvas cerradas arbitrarias en 2D.

 En pantalla: [DEMOSTRACIÓN] z(t) ∈ C \ R =⇒ c−k ̸= ck .

 Cámara y Sonido: Pull-back cenital mostrando el cierre del lazo y pausa contemplativa de `2.5 s`
  antes de pasar al Acto II.

  Locución: Mientras las señales reales viven atrapadas en la recta horizontal porque c−k es el conjugado
  exacto de c+k , una trayectoria compleja bidimensional rompe esa simetría: las amplitudes positivas y negativas
  son independientes, dibujando elipses cuya superposición puede trazar cualquier contorno cerrado.




4. ACTO II: Del Continuo al Silicio (Escenas 4, 5 y 6)
4.1 Escena 4: Límite T0 → ∞, Plancherel, Distribuciones y Residuos
```

## Plano 4.1 — Límite T0 → ∞ y el Par Continuo de Fourier

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 4 — Límite T0 → ∞, Plancherel, Distribuciones y Residuos

**Operación matemática central:** Límite de período → integral de Fourier

**Traducción visual V3:** El período crece; la separación entre líneas espectrales tiende a cero; la suma de Riemann se transforma en integral mediante una densidad de frecuencias.

**Óptica/cámara V3:** Dolly-out de 70 a 24 mm equivalente; las líneas discretas se aproximan y la cámara revela la densidad espectral continua.

**Continuidad:** El continuo conduce a la extensión L²/distribucional.

**Contenido fuente extraído del PDF v2:**

```text
 Tipo de plano: Deformación espectral continua de barras discretas hacia una densidad fˆ(ω).

 Visualización: Al crecer T0 → ∞, el espaciamiento ∆ω = 2π/T0 → dω , los coe
cientes caen como
  O(1/T0 ) pero T0 cn converge a fˆ(ω).

 En pantalla: [MODELO] fˆ(ω) = −∞ f (t)e−iωt dt, f (t) = 2π
                                    R∞                       R∞
                                                           1     ˆ     iωt dω .
                                                              −∞ f (ω)e

 Cámara y Sonido: Zoom-in sobre el eje ω mientras las líneas espectrales se funden en una envolvente
  continua.

  Locución: Al hacer tender el período T0 al in
nito para señales aperiódicas, el espaciamiento ∆ω = 2π/T0
  se vuelve in
nitesimal. La suma de Riemann muta en integral de
nida y nace la Transformada Continua de
  Fourier, cuyo factor 1/(2π) compensa exactamente la medida angular.
```
