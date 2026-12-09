# DFT-STUDIO V4.2 — primer bloque Manim

Esta implementación cubre cuatro planos de la Escena 1. No representa el largometraje completo.

| Plano | Implementación |
|---|---|
| M1.1 | Difusión térmica 1D con frontera de Dirichlet y transición separada a armónicos temporales, Parseval y energía por período |
| M1.2 | Par de fasores conjugados +k y -k para una señal real |
| M1.3 | Sumas parciales de Fourier y sobrepico local de Gibbs |
| M1.4 | Área del error cuadrático, cota esencial L∞ >= |Δ|/2 y exceso local 0.08949|Δ| |

## Ejecutar desde la raíz

    python production/manim/v4/render_shot.py --list
    python production/manim/v4/render_shot.py --validate-only
    python production/manim/v4/render_shot.py --shot M1.1 --quality l
    python production/manim/v4/render_shot.py --shot M1.2 --quality l
    python production/manim/v4/render_shot.py --shot M1.3 --quality l
    python production/manim/v4/render_shot.py --shot M1.4 --quality l

La calidad l sirve para revisión de composición; no equivale al render final. Los MP4 se guardan bajo el directorio estándar media/videos/.

## Modelo matemático y límites

- M1.1 fija L=1, alpha=1, condiciones homogéneas de Dirichlet y un perfil inicial unitario en [1/4, 3/4]. Primero presenta autofunciones espaciales sin(n*pi*x/L) y decaimiento real exp(-alpha*(n*pi/L)^2*t). Luego cambia explícitamente al dominio temporal de una señal periódica y presenta ortogonalidad y Parseval en un período. Las dos bases no se identifican entre sí.
- M1.3–M1.4 usan sign(sin x) con salto total Delta=2. El exceso de Gibbs es cerca de 0.17898 en unidades de amplitud, equivalente a 0.08949|Delta|. La cota esencial global mostrada es |Delta|/2=1; no es el exceso de Gibbs.
- La convergencia L2 se muestra numéricamente para esta onda cuadrada. La tasa global O(1/N) requiere hipótesis de regularidad a trozos con saltos y no se generaliza a toda función de L2.

## Estado real

Cuatro de 52 planos tienen escena implementada. Los otros 48 siguen pendientes. No se declaran aprobados, ni quedan fijados timecodes, sonido, sonificación o narración grabada. CI intentará renders de baja calidad; los MP4 requerirán inspección visual antes de aceptar los planos.
