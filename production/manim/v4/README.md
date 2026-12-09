# DFT-STUDIO V4.3 source / V4.4 working corrections — Manim

Implementación parcial de Acto I (Escenas 1 y 2), Acto III (Escenas 5 y 6), Acto IV (Escena 8) y Acto V (Escenas 9 y 10) y Acto VI (Escena 12), basada en `DFT-STUDIO_Guion_Definitivo_v4_3.pdf`.

| Plano | Implementación |
|---|---|
| M1.1 | Ecuación del calor 1D con frontera de Dirichlet y transición separada a armónicos temporales, Parseval y energía por período |
| M1.2 | Par de fasores conjugados para una señal real |
| M1.3 | Sumas parciales de Fourier y sobrepico local de Gibbs |
| M1.4 | Error cuadrático, cota esencial `L∞ ≥ |Δ|/2` y exceso local `0.08949|Δ|` |
| M2.1 | Comparación de `|x(t)|` y `|x(t)|²` para exponencial causal, sinc y coseno; normas L¹/L² y Cauchy–Schwarz |
| M2.2 | Proyección ortogonal sobre `V_N`, residual perpendicular y minimización de distancia |
| M2.3 | Desigualdad de Bessel, Parseval, energía por período y potencia media en resistencia |
| M2.4 | Cadena de siete fasores complejos y trayectoria periódica de la suma parcial |
| M2.5 | Elipse armónica no degenerada, segmento rotado y simetría hermítica real |
| M5.1 | Muestreo ideal con peine temporal y réplicas espectrales periódicas |
| M5.2 | Alias 7 kHz → 3 kHz a 10 kHz; reconstrucción sinc ideal no causal |
| M5.3 | Cuantización uniforme, SQNR y DTFT: ℓ¹ continua frente a clase L² periódica |
| M6.1 | DFT de secuencia finita, raíces de la unidad y simetría conjugada |
| M6.2 | Matriz Fourier no normalizada, unitariedad de U_N y Parseval discreto |
| M6.3 | Mariposas DIT/DIF y complejidad O(N log₂ N) |
| M6.4 | Fuga espectral, ventanas, Rayleigh y zero-padding |
| M6.5 | Convolución OLA/OLS por bloques y STFT compleja: magnitud, potencia y fase |
| M6.6 | Matriz prolata, autovalores DPSS y compromiso de ancho de banda multitaper |
| M8.3 | Geometría polo-cero, fase lineal FIR y minimalidad de realizaciones en espacio de estados |
| M8.4 | Cascada MAF en ST-DFT/True-RMS sin PLL/FLL; muescas y lóbulos laterales separados |
| M9.1 | MPM tradicional frente a ST-FFT adaptada por autovalores (S-TPAS) y L-TPAS con tres MAF |
| M9.2 | Cinco picos MSE, ventana rectangular/top-hat y corrección mediante núcleo sinc |
| M9.3 | Concordia/QFT, Stokes con factor 2 y bandas laterales 46.55/53.45 Hz |
| M9.4 | FBG en generador de 370 MVA; red 60 Hz y sub-bandas en segmentos de un minuto |
| M9.5 | Chirp PMSM, muestreo 10 kHz, PWM 10 kHz y filtro de 500 Hz |
| M9.6 | Espectro eólico -5/3 y dos polos de cavidad RF en la suma de residuos |
| M10.1 | SSVEP: espaciado de estímulos vs. Rayleigh; EEG bovino 100 Hz y wavelet de Schrödinger temporal |
| M10.2 | Cuantizador de 1 bit con dither y periodograma directo por eventos de cruce por cero |
| M10.3 | Conversión f=vn y PSD de aceleración con factor v³ |
| M10.4 | BGRAPPA en espacio-k: 510 TR de 1 s, 490 imágenes analizadas y fase estacionaria |
| M10.5 | Geometría MIMO-SAR bistática, expansión de Taylor, l1-magic e IFD |
| M10.6 | Mal condicionamiento CDI, lente plana OAM EDOF y parámetros de nanolitografía |
| M11.1 | NLSE sin restricción parabólica CFL, TDSE con PML y difusión fraccionaria en ℓᵖ(ℤ) |
| M11.2 | Interfaz crítica Drude y umbral de estabilidad de von Neumann |
| M11.3 | Cuatro cápsulas: onda subacuática, cascarón Flügge, viga Pasternak y SLIM |
| M11.4 | GFT/GHT, cubierta de ciclos y filtro de Hilbert con convención −j |
| M12.1 | Incertidumbre Gabor–Heisenberg externa y concentración 2D con regularidad Ahlfors |
| M12.2 | Inventario 57 PDFs + 4 imágenes y lagunas parciales M8.2–M8.3 |
| M12.3 | Mapa de representaciones con hipótesis de banda, soporte y ROC |
## Ejecutar desde la raíz

    python production/manim/v4/render_shot.py --list
    python production/manim/v4/render_shot.py --validate-only
    python production/manim/v4/render_shot.py --shot M1.1 --quality l
    python production/manim/v4/render_shot.py --shot M1.2 --quality l
    python production/manim/v4/render_shot.py --shot M1.3 --quality l
    python production/manim/v4/render_shot.py --shot M1.4 --quality l
    python production/manim/v4/render_shot.py --shot M2.1 --quality l
    python production/manim/v4/render_shot.py --shot M2.2 --quality l
    python production/manim/v4/render_shot.py --shot M2.3 --quality l
    python production/manim/v4/render_shot.py --shot M2.4 --quality l
    python production/manim/v4/render_shot.py --shot M2.5 --quality l
    python production/manim/v4/render_shot.py --shot M5.1 --quality l
    python production/manim/v4/render_shot.py --shot M5.2 --quality l
    python production/manim/v4/render_shot.py --shot M5.3 --quality l
    python production/manim/v4/render_shot.py --shot M6.1 --quality l
    python production/manim/v4/render_shot.py --shot M6.2 --quality l
    python production/manim/v4/render_shot.py --shot M6.3 --quality l
    python production/manim/v4/render_shot.py --shot M6.4 --quality l
    python production/manim/v4/render_shot.py --shot M6.5 --quality l
    python production/manim/v4/render_shot.py --shot M6.6 --quality l
    python production/manim/v4/render_shot.py --shot M8.3 --quality l
    python production/manim/v4/render_shot.py --shot M8.4 --quality l
    python production/manim/v4/render_shot.py --shot M9.1 --quality l
    python production/manim/v4/render_shot.py --shot M9.2 --quality l
    python production/manim/v4/render_shot.py --shot M9.3 --quality l
    python production/manim/v4/render_shot.py --shot M9.4 --quality l
    python production/manim/v4/render_shot.py --shot M9.5 --quality l
    python production/manim/v4/render_shot.py --shot M9.6 --quality l
    python production/manim/v4/render_shot.py --shot M10.1 --quality l
    python production/manim/v4/render_shot.py --shot M10.2 --quality l
    python production/manim/v4/render_shot.py --shot M10.3 --quality l
    python production/manim/v4/render_shot.py --shot M10.4 --quality l
    python production/manim/v4/render_shot.py --shot M10.5 --quality l
    python production/manim/v4/render_shot.py --shot M10.6 --quality l
La calidad `l` genera previews de baja resolución. No equivale al render final. Los MP4 se guardan bajo `media/videos/`.

## Modelos matemáticos

- M1.1 fija `L=1`, `α=1`, condiciones homogéneas de Dirichlet y un perfil inicial unitario en `[1/4, 3/4]`. Presenta primero autofunciones espaciales `sin(nπx/L)` y decaimiento `exp(-α(nπ/L)²t)`; después cambia al dominio temporal de una señal periódica. Las dos bases no se identifican entre sí.
- M1.3–M1.4 usan `sign(sin x)`, con salto total `Δ=2`. El exceso local de Gibbs es aproximadamente `0.17898`, es decir `0.08949|Δ|`. La cota esencial global `|Δ|/2=1` no es el exceso de Gibbs.
- La convergencia L² y la tasa cuadrática `O(1/N)` se ilustran para la onda cuadrada con salto; esta tasa no se generaliza a cualquier función de L².
- M2.1 usa `exp(-t)u(t)`, `sinc(t)=sin(t)/t` y `cos(t)`. Se muestra `||exp(-t)u||₁=1`, `||exp(-t)u||²₂=1/2` y `∫R sinc²(t)dt=π`.
- M2.2 presenta el teorema de proyección en un subespacio finito V_N. El residual es ortogonal a V_N y la desigualdad de Pitágoras demuestra la aproximación óptima.
- M2.4 ordena los modos de `k=-3` a `k=3`; cada brazo representa `c_k exp(ikω₀t)`, con radio constante `|c_k|`, fase inicial `arg(c_k)` y velocidad angular `kω₀`.
- M5.1 usa un ejemplo de dos tonos por debajo de Nyquist para mostrar el peine de muestreo y las réplicas separadas por `f_s`.
- M5.2 muestra que `cos(2π·7000t)` y `cos(2π·3000t)` tienen las mismas muestras a `f_s=10 kHz`. La sinc ideal recupera la representación de banda base compatible con las muestras, no el tono analógico de 7 kHz ya plegado. El interpolador ideal tiene soporte infinito y es no causal.

- M11.1: «sin CFL» excluye la restricción parabólica τ~h², no las exigencias de precisión; TDSE de masa variable con PML.
- M11.2: umbral de von Neumann; estabilidad espacial en ξ distinta de polos temporales en z.
- M11.3: cuatro aplicaciones físicas independientes; faltan registros bibliográficos completos de Tan, Shi y Lv antes de aceptación científica.
- M11.4: unidad imaginaria j y 252 aristas como resultado heurístico, no óptimo global certificado.
- M12.1: cotas de concentración no convexa bajo fronteras máximamente Ahlfors-regulares; Gabor–Heisenberg es puente externo.
- M12.2: 61 recursos y lagunas parciales M8.2–M8.3.
- M12.3: flechas entre espacios condicionadas por banda limitada, soporte y ROC.

## Estado y límites

Treinta y nueve de 52 planos tienen fuente Manim implementada; los otros 13 permanecen pendientes. M9.1–M12.3 corresponden a fichas de corrección de trabajo V4.4, mientras los campos de transcripción original conservan V4.3. Los estados de preview, QA visual y aprobación científica son independientes: el código fuente no equivale a aprobación. M2.3 y M2.5 cuentan con escenas Manim y pruebas numéricas; QA visual y aprobación científica siguen pendientes. Timecodes, demostraciones, sonido y locución grabada siguen pendientes.

## Correcciones de trabajo V4.4 (Acto V)

La transcripción V4.3 se conserva en los campos fuente del manifiesto. Para M9.1–M12.3, las propuestas de corrección y las locuciones de trabajo se registran por separado en `working_v44_*` y en:

- `docs/production/DFT_STUDIO_V4_4_WORKING_SHOTS_M9_1_M9_6.md`
- `docs/production/DFT_STUDIO_V4_4_WORKING_SHOTS_M10_1_M10_6.md`
- `docs/production/DFT_STUDIO_V4_4_WORKING_SHOTS_M11_1_M12_3.md`

M10.1 distingue espaciado de estímulos de resolución de Rayleigh; M10.2 presenta periodogramas por eventos de cruce por cero; M10.3 usa la relación dimensional con (v^3); M10.4 corrige el TR de fMRI; M10.5 emplea la geometría bistática y los métodos Taylor/l1-magic/IFD citados; M10.6 describe propagación OAM casi invariante a difracción en una región EDOF, no eliminación total de difracción.

**Alcance:** 32 fuentes Manim de 52 planos; 20 pendientes. Preview, QA visual y aprobación científica siguen siendo estados independientes. La capa V4.4 no es todavía un PDF maestro compilado.
