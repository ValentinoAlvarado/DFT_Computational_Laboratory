# SCENE 07 — Concentración espectral óptima: Slepian / DPSS y cotas KRD

**Producción:** *El espectro y el plano complejo*  
**Identificación:** `PELICULA-07` / `SC07`  
**Timecode:** `20:31–23:56`  
**Duración:** 205 s exactos · 12 300 fotogramas a 60 FPS  
**Clase Manim:** `Scene07SlepianDPSSConcentration`  
**Rama compartida:** `production/dft-studio-v4-4-render-audit`

## Principio científico y trazabilidad

La concentración tiempo–frecuencia se formula como un problema variacional: entre las secuencias unitarias de longitud N, los autovectores de la matriz prolata maximizan sucesivamente, bajo ortogonalidad, la fracción de energía DTFT contenida en [−W,W].

\[
B[m,n]=
\begin{cases}
\dfrac{\sin(2\pi W(m-n))}{\pi(m-n)},&m\ne n,\\
2W,&m=n,
\end{cases}
\qquad Bs_k=\lambda_k s_k,
\qquad \sum_k\lambda_k=\operatorname{tr}(B)=2NW.
\]

La concentración de cada DPSS se contrasta con una integración numérica independiente de \(|S_k(f)|^2\) en la banda. La matriz prolata se construye aparte para comprobar traza y residuo del problema propio.

### Evidencia

- **R2 — reimplementación numérica documentada:** operador prolato de una dimensión, autovalores DPSS y cotas KRD. Son cálculos reproducibles del modelo, no mediciones de laboratorio.
- **S1 — demostración sintética:** señal de dos tonos con ruido coloreado para multitaper; dominio 2D discreto no convexo (cuadrado menos disco) para ilustrar concentración interior/frontera.
- **No afirmado:** no se reproduce una constante geométrica ajustada del teorema 2D de Marceca et al. (2024).

## Desglose de planos y tiempo

| Plano | Timecode | Duración | Imagen y acción | Dato / HUD |
|---|---:|---:|---|---|
| E7.1 | 20:31–21:05 | 34 s | La matriz sinc heredada de E6.5 se despliega primero como operador prolato; después aparecen el mapa de calor de B y la DTFT principal con la banda admisible sombreada. | \(Bs_k=\lambda_k s_k\); \(\operatorname{tr}(B)=2NW\). Caso base N=1000, W=1/8. |
| E7.2 | 21:05–21:45 | 40 s | Comparación legible de s₀, s₂₅₀ y s₃₀₀: forma temporal a la izquierda, DTFT en dB a la derecha y banda [−W,W] sombreada; perfil completo con los 12 índices de transición resaltados. | 244 concentrados, 12 intermedios, 744 poco concentrados; tr(B)=250. |
| E7.3 | 21:45–22:30 | 45 s | Barrido numérico de NW y comparación de cotas previas frente a KRD. | N=1000, W=1/8, ε=10⁻³: Zhu–Wakin 1806, Boulsane et al. 1000, Slepian rápido 185, KRD T1 14, T2 23; conteo DPSS 12. |
| E7.4 | 22:30–23:12 | 42 s | Señal S1 y siete periodogramas multitaper con promedio; modos propios de operador 2D sobre un cuadrado con hueco circular. | \(\widehat P_{MT}(f)=K^{-1}\sum_k|X_k(f)|^2\). La visual 2D se rotula S1. |
| E7.5 | 23:12–23:56 | 44 s | El plano se despeja hasta el contorno vectorial exterior del Nautilus ya presente en el repositorio; aparecen tangente y normal. | \(\Gamma\subset\mathbb R^2\cong\mathbb C\); proyección 2D. Handoff a Scene 08. |

**Integridad temporal:** 34 + 40 + 45 + 42 + 44 = 205 s. Las entradas y salidas están incluidas; no se añaden segundos.

## Caso numérico de referencia

N=1000, W=1/8, ε=10⁻³, NW=125 y 2NW=250.

| Magnitud | Resultado |
|---|---:|
| tr(B) | 250.0 |
| λ ≥ 1−ε | 244 |
| ε < λ < 1−ε | 12 |
| λ ≤ ε | 744 |
| KRD, Teorema 1 | 14 |
| KRD, Teorema 2 | 23 |

La cota del Teorema 2 se evalúa primero como cota real (≈23.2870282). Al ser entero el conteo de autovalores, su mayor entero inferior que sigue siendo cota válida es 23. La razón de concentración se contrasta con integración DTFT en una rejilla densa; para los modos de prueba, el error frente a λₖ es menor que 10⁻⁸.

## Dirección visual

Fondo #0B101B; retícula #26394C; modos concentrados en cian #38BDF8; transición en ámbar #F59E0B; modos bajos en #475569; KRD T1 en #10B981 y T2 en #F43F5E. Ecuaciones legibles, sin superposición. La pista de voz es independiente y el MP4 Manim permanece sin audio incrustado.

## Recursos y continuidad

- Entrada heredada: matriz sinc, ventana temporal finita y banda de frecuencia de E6.5.
- Contorno utilizado: `assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg`, viewBox 1500 × 1024, vector cerrado source-derived.
- Salida: Γ normalizada en coordenadas de imagen con primeros vectores T y N.
- No inferir septos, cámaras ni volumen 3D del Nautilus a partir de la proyección 2D.
- Scene 08 es responsable de validar/extraer la máscara y parametrizar Γ por longitud de arco.

## Validación y render

```bash
uv sync --locked --extra dev --extra cinema
uv pip install --python .venv/bin/python "scipy==1.17.0"
uv run pytest tests/test_scene07_math.py -q
uv run ruff check src/dft_studio/experiments/scene_07_slepian_dpss_concentration.py tests/test_scene07_math.py production/manim/v5/scene_07_slepian_dpss_concentration.py
uv run manim --renderer=cairo --resolution 1920,1080 --fps 60 --disable_caching --media_dir outputs/scene07_master production/manim/v5/scene_07_slepian_dpss_concentration.py Scene07SlepianDPSSConcentration
```

La entrega aceptable es el render nativo de ManimCE a 1920×1080 y 60 FPS: H.264/yuv420p, 205.000 s y 12 300 fotogramas. Un montaje reescalado, con fotogramas duplicados o generado fuera de Manim no constituye el máster.

## Fuentes

1. D. Slepian, “Prolate spheroidal wave functions, Fourier analysis, and uncertainty—V: The discrete case,” *Bell System Technical Journal*, 1978.
2. S. Karnik, J. Romberg y M. A. Davenport, “Improved bounds for the eigenvalues of prolate spheroidal wave functions and their discrete analogues,” *Applied and Computational Harmonic Analysis*, 2021, DOI: 10.1016/j.acha.2021.04.002.
3. F. Marceca, J. M. Romero y A. Speckbacher, “Time-frequency concentration on general domains in higher dimensions,” *Analysis & PDE*, 2024, DOI: 10.1007/s00205-024-01979-9.
4. `PELICULA.docx`, Escena 7, secciones 1–9: guion y especificación autorizados.
