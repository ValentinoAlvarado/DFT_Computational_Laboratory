# DFT-STUDIO — Desarrollo matemático ampliado de Transformada Z V3

**Rol:** bloque matemático obligatorio dentro de Acto IV. El tratamiento de cuatro planos del v2 es un índice temático, no el techo de profundidad.

## Secuencia conceptual V3

### Z-01. De secuencia a función compleja

Para una secuencia bilateral `x[n]`,

\[
X(z)=\sum_{n=-\infty}^{\infty}x[n]z^{-n},\qquad z\in\mathbb C.
\]

La transformada solo existe en la región donde converge la serie. Escribir `z=re^{j\omega}` separa radio de frecuencia angular. Si la circunferencia unidad pertenece a la ROC y se cumplen las condiciones de convergencia, la DTFT se obtiene como `X(e^{j\omega})`.

La transformación unilateral se define para secuencias causales o problemas con condiciones iniciales:

\[
X^+(z)=\sum_{n=0}^{\infty}x[n]z^{-n}.
\]

No confundir ambas definiciones: sus propiedades de desplazamiento incluyen o no términos de condiciones iniciales.

### Z-02. ROC: la geometría que completa la expresión racional

La misma expresión racional puede corresponder a secuencias diferentes según su ROC. Para `a\neq0`:

\[
X(z)=\frac{1}{1-az^{-1}}.
\]

- Secuencia derecha `a^n u[n]`: `|z|>|a|`.
- Secuencia izquierda `-a^n u[-n-1]`: `|z|<|a|`.

Una secuencia bilateral puede producir una ROC anular entre polos. La región de convergencia es parte de la transformada, no una anotación opcional.

### Z-03. Propiedades y operadores de desplazamiento

Bilateral:

\[
\mathcal Z\{x[n-n_0]\}=z^{-n_0}X(z),
\]

\[
\mathcal Z\{a^n x[n]\}=X(z/a),
\]

\[
\mathcal Z\{x[n]*h[n]\}=X(z)H(z),
\]

bajo las respectivas ROC compatibles. La escena debe derivar al menos un desplazamiento y una convolución, no solo enumerar identidades.

Unilateral: al desplazar `x[n]`, aparecen términos de condiciones iniciales; derivarlos explícitamente para el caso de primer orden que se elija.

### Z-04. Inversión por contorno

Cuando se satisfacen las condiciones de contorno y la ROC contiene el contorno circular de integración:

\[
x[n]=\frac{1}{2\pi j}\oint_C X(z)z^{n-1}\,dz.
\]

La inversión puede resolverse por residuos para funciones racionales. El contorno debe pertenecer a la ROC; la selección de polos encerrados depende de `C`. Evitar presentar la suma de residuos como regla sin hipótesis.

### Z-05. Sistemas LTI y ecuaciones en diferencias

Para un sistema LTI:

\[
y[n]=x[n]*h[n],\qquad H(z)=\frac{Y(z)}{X(z)}.
\]

Una ecuación en diferencias general:

\[
y[n]+\sum_{k=1}^{P}a_k y[n-k]=\sum_{k=0}^{Q}b_k x[n-k]
\]

produce, bajo condiciones iniciales nulas para la función de transferencia,

\[
H(z)=\frac{\sum_{k=0}^{Q}b_k z^{-k}}{1+\sum_{k=1}^{P}a_k z^{-k}}.
\]

Mostrar cómo la memoria, los retardos y las realimentaciones se convierten en potencias de `z^{-1}`.

### Z-06. Polos, ceros, respuesta frecuencial y causalidad

Factorizar `H(z)` y mostrar que sobre `|z|=1`, cuando esa circunferencia pertenece a la ROC,

\[
|H(e^{j\Omega})|=|K|\frac{\prod_i|e^{j\Omega}-z_i|}{\prod_m|e^{j\Omega}-p_m|}.
\]

La cámara debe seguir `\Omega` sobre el círculo unidad y construir magnitud y fase desde distancias a ceros y polos. Para sistemas racionales causales, la ROC queda exterior al polo de mayor módulo.

### Z-07. Estabilidad BIBO

Para un sistema LTI discreto:

\[
\sum_{n=-\infty}^{\infty}|h[n]|<\infty.
\]

Para un sistema racional con ROC estándar, BIBO requiere que la circunferencia unidad esté contenida en la ROC. En una realización causal racional, todos los polos deben estar estrictamente dentro del círculo unidad. Mostrar contraejemplo anti-causal estable con ROC interior o anular, para no identificar estabilidad con causalidad.

### Z-08. FIR e IIR: estructura y fase

FIR:

\[
H_{\rm FIR}(z)=\sum_{k=0}^{M}b_k z^{-k}.
\]

Es estable BIBO por tener respuesta impulsional finita. La fase lineal requiere coeficientes simétricos o antisimétricos (con las clases de tipo I–IV y restricciones de longitud correspondientes); no se deduce solo de ser FIR.

IIR: respuesta impulsional generalmente infinita y polos no triviales. Su estabilidad causal exige polos dentro del círculo unidad.

### Z-09. Transformada bilineal y warping

\[
s=\frac{2}{T}\frac{1-z^{-1}}{1+z^{-1}},\qquad
\Omega=\frac{2}{T}\tan\left(\frac{\omega}{2}\right).
\]

El eje imaginario se mapea en el círculo unidad y el semiplano izquierdo al interior del disco. El warping no es lineal; prewarping corrige una frecuencia crítica. Mostrar cómo se resuelve una frecuencia objetivo y verificar numéricamente el módulo/fase.

### Z-10. Promedio móvil MAF en cascada

Para una ventana de longitud `L`:

\[
H_L(z)=\frac{1}{L}\frac{1-z^{-L}}{1-z^{-1}},\qquad H_L(1)=1
\]

con singularidad removible en `z=1` y ceros no triviales en `z=e^{j2\pi m/L}`, `m=1,\dots,L-1`. La cascada multiplica las funciones de transferencia y combina sus ceros/muescas.

La parametrización temporal de Terriche et al. (2022) tiene una discrepancia entre Ecs. 20–23 y conclusión/Fig. 7: se conservan las dos secuencias publicadas (10/5/10 ms y 5/10/5 ms) hasta verificar el original íntegro. No inventar una única suma de ventanas.

### Z-11. Relación con espacio de estados

\[
x[n+1]=Ax[n]+Bu[n],\qquad y[n]=Cx[n]+Du[n],
\]

\[
H(z)=C(zI-A)^{-1}B+D.
\]

Los polos de la función de transferencia están ligados a los autovalores de `A` (salvo cancelaciones/no observabilidad/no controlabilidad). Visualizar el resolvente y sus singularidades; mostrar por qué el sistema de estados contiene la dinámica.

## Dirección V3 para el capítulo

No usar cuatro pantallas ni paneles. Empezar con una secuencia real `x[n]`; cada retardo aparece como un vector de memoria. La variable `z` se introduce como plano complejo y la suma Z como una familia de radios/rotaciones ponderadas. La ROC emerge como región de convergencia; polos perforan la región; el círculo unidad se recorre ópticamente para evaluar la respuesta. El contorno se abre en una integral y los residuos dejan contribuciones. Después se transforma la misma estructura en diagrama LTI, pasa a FIR/IIR y culmina en las muescas exactas del MAF. Todos los objetos son parametrizados y cada transición expresa una equivalencia real.

## Estado epistémico

Las fórmulas anteriores son **marco matemático estándar complementario** y deben etiquetarse como tal hasta que el syllabus EE-410 o un texto del corpus proporcione páginas explícitas. El artículo Terriche et al. respalda el caso MAF aplicado; sus detalles se contrastan contra el PDF original. Las escenas no deben atribuir estas fórmulas estándar a un artículo que no las deriva.