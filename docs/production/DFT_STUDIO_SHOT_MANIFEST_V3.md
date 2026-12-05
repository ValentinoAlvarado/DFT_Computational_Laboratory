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

## Plano 1.1 — El Problema del Calor y la Intuición Espectral

**Acto:** I — Del Calor al Espacio de Hilbert (Escenas 1, 2 y 3)

**Escena:** 1 — Fourier 1807/1822, Series, Dirichlet y Gibbs

**Operación matemática central:** Campo físico → modos propios

**Traducción visual V3:** La temperatura se origina en oscuridad; el perfil inicial se descompone en modos que se extinguen con tasas n². La cámara sigue un modo alto hasta su desaparición y termina sobre el fundamental.

**Continuidad:** La onda restante se convierte en base trigonométrica del plano siguiente.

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

**Operación matemática central:** Campo físico → modos propios

**Traducción visual V3:** La temperatura se origina en oscuridad; el perfil inicial se descompone en modos que se extinguen con tasas n². La cámara sigue un modo alto hasta su desaparición y termina sobre el fundamental.

**Continuidad:** La onda restante se convierte en base trigonométrica del plano siguiente.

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

**Operación matemática central:** Campo físico → modos propios

**Traducción visual V3:** La temperatura se origina en oscuridad; el perfil inicial se descompone en modos que se extinguen con tasas n². La cámara sigue un modo alto hasta su desaparición y termina sobre el fundamental.

**Continuidad:** La onda restante se convierte en base trigonométrica del plano siguiente.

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

**Operación matemática central:** Campo físico → modos propios

**Traducción visual V3:** La temperatura se origina en oscuridad; el perfil inicial se descompone en modos que se extinguen con tasas n². La cámara sigue un modo alto hasta su desaparición y termina sobre el fundamental.

**Continuidad:** La onda restante se convierte en base trigonométrica del plano siguiente.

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

**Operación matemática central:** Geometría funcional y proyección

**Traducción visual V3:** Una señal se convierte en vector de Hilbert; el producto interno abre el ángulo y la proyección deja un residuo ortogonal. La cámara rota hasta alinear base, señal y error.

**Continuidad:** El residuo se transforma en energía; la energía en coeficientes.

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

**Operación matemática central:** Geometría funcional y proyección

**Traducción visual V3:** Una señal se convierte en vector de Hilbert; el producto interno abre el ángulo y la proyección deja un residuo ortogonal. La cámara rota hasta alinear base, señal y error.

**Continuidad:** El residuo se transforma en energía; la energía en coeficientes.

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

**Operación matemática central:** Fasores → curva compleja

**Traducción visual V3:** Los fasores positivo y negativo nacen en el origen y se suman vectorialmente. La resultante describe círculo o elipse; luego varios radios se articulan y trazan una curva.

**Continuidad:** La parametrización finita se aproxima al límite continuo de Fourier.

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

**Operación matemática central:** Fasores → curva compleja

**Traducción visual V3:** Los fasores positivo y negativo nacen en el origen y se suman vectorialmente. La resultante describe círculo o elipse; luego varios radios se articulan y trazan una curva.

**Continuidad:** La parametrización finita se aproxima al límite continuo de Fourier.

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

## Plano 4.2 — Convergencia en L2 (R) (l.i.m.), Plancherel y Distribuciones S ′ (R)

**Acto:** I — I: Del Continuo al Silicio (Escenas 4, 5 y 6)

**Escena:** 4 — Límite T0 → ∞, Plancherel, Distribuciones y Residuos

**Operación matemática central:** Plancherel y distribuciones

**Traducción visual V3:** La norma temporal y la espectral se conservan. Una señal L² se aproxima por una familia densa; los impulsos aparecen como distribuciones, no como funciones ordinarias.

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

**Operación matemática central:** Muestreo e identificabilidad

**Traducción visual V3:** Un peine de Dirac multiplica en tiempo y replica el espectro. Dos frecuencias distintas colapsan sobre la misma secuencia al exceder Nyquist; el anti-alias filtra antes de muestrear.

**Continuidad:** Las muestras discretas viven en la DTFT periódica.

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

**Operación matemática central:** Muestreo e identificabilidad

**Traducción visual V3:** Un peine de Dirac multiplica en tiempo y replica el espectro. Dos frecuencias distintas colapsan sobre la misma secuencia al exceder Nyquist; el anti-alias filtra antes de muestrear.

**Continuidad:** Las muestras discretas viven en la DTFT periódica.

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

**Operación matemática central:** Fotografía → frontera 2D

**Traducción visual V3:** La imagen real aparece desde negro; la máscara se revela como región observada; el contorno se extrae sin inventar anatomía. La cámara sigue la frontera completa.

**Continuidad:** La frontera se parametriza por longitud de arco.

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

## Plano 7.2 — Extracción del Contorno Cerrado (5.985 Vértices) y Escala de Píxeles

**Acto:** I — II: Caso Protagonista  El Nautilus Real (Escena 7 Ampli-

**Escena:** 7 — Geometría Descriptiva, Parametrización, Marco de Frenet y Epiciclos

**Operación matemática central:** Fotografía → frontera 2D

**Traducción visual V3:** La imagen real aparece desde negro; la máscara se revela como región observada; el contorno se extrae sin inventar anatomía. La cámara sigue la frontera completa.

**Continuidad:** La frontera se parametriza por longitud de arco.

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

**Operación matemática central:** Longitud de arco frente a polar

**Traducción visual V3:** El parámetro de arco avanza con velocidad constante; rayos desde centroides distintos muestran múltiples intersecciones, invalidando una sola r(θ).

**Continuidad:** La curva regular parametrizada admite tangente, normal y curvatura.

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

**Operación matemática central:** Longitud de arco frente a polar

**Traducción visual V3:** El parámetro de arco avanza con velocidad constante; rayos desde centroides distintos muestran múltiples intersecciones, invalidando una sola r(θ).
