# ESCENA 09 — Plano Z, ROC, Möbius y filtros FIR/IIR

**Película:** *El espectro y el plano complejo*  
**Identificador:** PELICULA-09  
**Timecode:** 27:21–30:51  
**Duración:** 210 s · 12 600 fotogramas a 60 FPS  
**Clase:** `Scene09ZPlaneROCFilters`

## Objetivo

Construir la conexión entre el semiplano izquierdo del plano `s` y el disco unitario del plano `z`, interpretar la ROC como parte constitutiva de la transformada Z y deducir causalidad y estabilidad BIBO. La escena termina con la geometría polo–cero de filtros FIR/IIR y una cascada de tres promedios móviles, entregando un espectro naval con deriva de 60 a 64 Hz.

## Planos

| Plano | Tiempo | Duración | Construcción visual |
|---|---:|---:|---|
| E9.1 | 27:21–28:01 | 40 s | El semiplano izquierdo se transporta al disco unidad mediante (z=e^{sT_s}); el eje imaginario se lleva al círculo unidad. Se contrasta con la transformación bilineal de Möbius. |
| E9.2 | 28:01–28:43 | 42 s | La misma expresión racional adopta ROC exterior, interior o anular; se despliega la diferencia entre causalidad y estabilidad BIBO. |
| E9.3 | 28:43–29:28 | 45 s | Polos y ceros generan magnitud y fase; se comparan FIR simétrico, IIR Butterworth y realización de espacio de estados. |
| E9.4 | 29:28–30:12 | 44 s | Singularidad removible en (z=1), respuesta de 1/2/3 MAF y muescas de la cascada. La curva RC es una referencia S1. |
| E9.5 | 30:12–30:51 | 39 s | El espectro de la señal sintética naval se desplaza desde 60 hasta 64 Hz y ocupa el encuadre de la escena siguiente. |

## E9.1 — Mapeo conforme

La transformación exponencial (z=e^{sT_s}) mapea (Re(s)<0) al interior de (|z|<1), mientras que el eje imaginario se proyecta sobre (|z|=1). La transformación bilineal

[
z=rac{1+sT_s/2}{1-sT_s/2}
]

es una transformación de Möbius que mapea el semiplano izquierdo al disco unitario y el eje imaginario al círculo unidad. Su correspondencia frecuencial es no lineal:

[
Omega=rac{2}{T_s}	anleft(rac{omega}{2}ight).
]

No deben presentarse ambas transformaciones como idénticas: comparten la correspondencia de regiones de estabilidad, pero tienen mapas de frecuencia distintos.

## E9.2 — ROC, causalidad y BIBO

Para (X(z)=1/(1-az^{-1})), (a
e0):

- (a^n u[n]): ROC (|z|>|a|), secuencia derecha y causal.
- (-a^n u[-n-1]): ROC (|z|<|a|), secuencia izquierda y anticausal.

La ROC bilateral puede ser anular. La estabilidad BIBO exige que la circunferencia unidad esté contenida en la ROC; no equivale a causalidad. Para sistemas racionales causales, los polos deben estar estrictamente dentro del círculo unidad.

## E9.3 — Polo–cero, FIR/IIR y espacio de estados

La respuesta en frecuencia se obtiene sobre (z=e^{jOmega}):

[
|H(e^{jOmega})|=|K|,
rac{prod_i|e^{jOmega}-z_i|}
{prod_m|e^{jOmega}-p_m|}.
]

Se contrastan las respuestas mediante geometría polo–cero, evaluación polinómica y espacio de estados (H(z)=C(zI-A)^{-1}B+D). El FIR tiene respuesta impulsional finita; la fase lineal requiere simetría/antisimetría de coeficientes. La estabilidad causal IIR requiere polos estrictamente interiores.

## E9.4 — Cascada MAF

[
H_L(z)=rac{1}{L}rac{1-z^{-L}}{1-z^{-1}},quad H_L(1)=1.
]

Con (f_s=5,mathrm{kHz}), los segmentos 5/10/5 ms corresponden a 25/50/25 muestras. La fuente de Terriche et al. contiene una discrepancia en el orden de ventanas (5/10/5 y 10/5/10 ms); el plano implementa la variante elegida por el guion y registra la alternativa. La referencia RC usa (	au=20,mathrm{ms}) como demostración sintética, no como coeficientes extraídos del artículo.

La formulación L-TPAS se mantiene en lazo abierto. No se atribuye PLL/FLL sin evidencia. Las respuestas calculadas son clase S1 y no reproducen las medidas de a bordo.

## E9.5 — Continuidad

Entrada: círculo unidad y semiplano izquierdo, recibidos de la Escena 8.

Salida: espectro de señal sintética con (f_0(t):60	o64,mathrm{Hz}), banda de visualización 40–80 Hz, normalizado a su máximo. La señal es un puente S1 de continuidad, no una medición de una micro-red naval.

## Paleta y dirección

Fondo `#0B101B); tinta `#F8FAFC`; círculo unidad/cian `#38BDF8`; transformaciones/ámbar `#F59E0B`; estabilidad/verde `#10B981`; polos/error/crimson `#E56B78`. La geometría nace de puntos, regiones, operadores y curvas calculadas; no se usan paneles de interfaz.

## Sonido y locución

Render Manim silencioso. Locución independiente a 140 ppm. SFX: barrido continuo en el transporte (s	o z), pulso grave en la separación ROC/causalidad, tonos breves al revelar polos/ceros y barrido ascendente sincronizado con la deriva 60–64 Hz. La pista de voz no se incrusta en el MP4 de animación.

## Validación

Ver `tests/test_scene09_math.py` y `src/dft_studio/experiments/scene_09_z_plane_filters.py`. Duración prevista: 210 s. La comprobación dinámica `construct()` falla si los fotogramas renderizados no suman 12 600.
