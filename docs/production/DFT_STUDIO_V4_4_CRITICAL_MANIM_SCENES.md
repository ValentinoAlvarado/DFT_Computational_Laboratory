# V4.4 — prototipos Manim críticos

Módulo: `production/manim/scenes/v4_4_critical_scenes.py`

## Escenas incluidas

| Plano del guion | Clase Manim | Alcance |
|---|---|---|
| M1.1 | `M11HeatEquation` | Difusión térmica 1D por modos seno amortiguados; transición explícita a `φ_n(t)=e^{inω₀t}` y ortogonalidad en `L²([0,T₀])`. |
| M1.4 | `M14GibbsL2LInf` | Comparación sincronizada de `N=5,25,125,500`; error cuadrático integrado, cota esencial `|Δ|/2` y sobrepico asintótico de Gibbs. |
| M4.3 | `M43SEMGEMStoryboard` | Storyboard causal GEM/SEM, paquete gaussiano, 18 marcadores de polos en el semiplano inferior y tiempos 0/5/10/15 s. **S1 conceptual, no reproducción numérica de la Fig. 5.** |

## Render de inspección

Desde la raíz del repositorio:

```powershell
uv sync --extra dev --extra cinema
uv run manim -ql --disable_caching production/manim/scenes/v4_4_critical_scenes.py M11HeatEquation
uv run manim -ql --disable_caching production/manim/scenes/v4_4_critical_scenes.py M14GibbsL2LInf
uv run manim -ql --disable_caching production/manim/scenes/v4_4_critical_scenes.py M43SEMGEMStoryboard
```

`-ql` genera material de baja resolución para inspección, no el máster 1080p60. No elevar calidad hasta revisar el MP4 completo, el contacto de fotogramas, los límites de encuadre, la legibilidad de ecuaciones y la integridad del último frame.

## Límites de fidelidad

- M1.1 usa una condición inicial rectangular centrada `L/3 < x < 2L/3`; los coeficientes de su serie seno se calculan analíticamente y los modos se amortiguan mediante `e^{-α(nπ/L)^2t}`. Es una simulación pedagógica determinista de la ecuación del calor, no un dato experimental del corpus.
- M1.4 aproxima `sgn(sin t)` por su serie seno impar. El error `L²` se integra numéricamente sobre un período; la cota `L∞` y la altura de Gibbs se muestran por separado.
- M4.3 toma del guion `L=5 m`, `M=1 kg`, `μ=1 kg m⁻¹`, `T=1 N`, la truncación `-9≤j≤8` y los instantes indicados. La velocidad `c=√(T/μ)=1 m/s` se deriva de esos parámetros. El PDF no proporciona la tabla de polos complejos ni residuos. Por tanto, la nube de polos y las curvas de comparación son ilustrativas, están marcadas S1 y no deben presentarse como datos ni como réplica cuantitativa de Wilks et al. (2025). Para una reproducción R2 hace falta implementar el operador `P`, calcular `ω_j` y residuos con las convenciones del artículo, y confrontar los perfiles con la Fig. 5/datos fuente.
