# DFT-STUDIO — Auditoría inicial del guion maestro V4

**Fuente:** `DFT-STUDIO_Guion_Definitivo_v4.pdf` (24 páginas).  
**SHA-256:** `706d46548845751f73c1420550f5122536f3e6c4d74052ed297fe42870741902`  
**Estado:** transcripción estructurada y auditoría preliminar; NO es aprobación científica, narrativa ni audiovisual.

## Inventario comprobado

- 52 encabezados `M#.#`, 52 IDs únicos; 6 actos y 12 escenas.
- Planes por acto: 9 en Acto 1, 7 en Acto 2, 9 en Acto 3, 8 en Acto 4, 16 en Acto 5, 3 en Acto 6.
- Nautilus: M7.1–M7.4, cuatro planos (7.7% del inventario); queda como ejemplo geométrico de epiciclos, no como protagonista.

## Conteo de locución y duración

- Declarado en portada/auditoría del PDF: **5,915 palabras**.
- Conteo reproducible de los 52 bloques `Locución:` por separación de espacios: **5,915 palabras**, coincidente con el total declarado en el PDF.
- Un tokenizador léxico Unicode devuelve **5,994 unidades** porque segmenta de otra forma números, símbolos y compuestos; no es un recuento editorial comparable.
- El recuento de 5,915 queda confirmado para el texto extraído del PDF con el criterio de separación por espacios.

| Ritmo | Locución extraída | + 4 min demos + 2 min transiciones |
|---:|---:|---:|
| 130 pal/min | 45:30 | 51:30 |
| 140 pal/min | 42:15 | 48:15 |
| 145 pal/min | 40:48 | 46:48 |
| 150 pal/min | 39:26 | 45:26 |

El PDF declara 120 s como 10 s por cambio entre 12 escenas. Hay 11 fronteras internas entre escenas; faltan por asignar 10 s (por ejemplo, apertura/cierre) o ajustar el subtotal a 110 s.

Para 42:00 totales manteniendo 6:00 no locutados, quedan 36:00 de voz. El objetivo aproximado de palabras y el recorte desde el conteo por espacios serían:

| Ritmo | Palabras objetivo (36 min) | Recorte desde conteo extraído |
|---:|---:|---:|
| 130 pal/min | 4,680 | 1,235 |
| 140 pal/min | 5,040 | 875 |
| 145 pal/min | 5,220 | 695 |
| 150 pal/min | 5,400 | 515 |

No recomiendo aplicar ese recorte antes de grabar una lectura cronometrada y asignar las demostraciones a planos concretos. A 145 pal/min el recorte calculado es 695 palabras; a 140 pal/min, 875; a 150 pal/min, 515.

## Inconsistencias y puertas de revisión

1. **“100% fuentes” no es sostenible** en la portada: el guion reconoce lagunas del corpus y datos del usuario. Sustituir por “trazabilidad declarada; validación fuente por fuente pendiente”.
2. **Delta de inventario mal explicado:** las altas explícitas y desdoblamientos de la matriz implican nueve IDs nuevos; la condensación del Nautilus elimina seis. El neto es +3 (49 → 52), pero el texto habla de siete planos técnicos añadidos. Publicar una tabla puente que explique cada alta, split y fusión.
3. **Trazabilidad del bloque 4.3 inconsistente:** la matriz agrupa v2 `4.3` → M4.1–M4.3; las fichas citan `4.3a`, `4.3b`, `4.3c`. Resolver con los encabezados reales del PDF v2 y documentar cualquier ID creado editorialmente.
4. **M1.1 — calor:** no presentar `e^{inω₀t}` como el modo temporal que decae por el número de onda; la difusión térmica requiere modos espaciales y factores `e^{-αλₙt}` con condiciones de frontera explícitas.
5. **M2.1 — espacios funcionales:** L¹ no es un espacio de Hilbert en general. Enmarcar como integrabilidad L¹ frente a energía L² y estructura de Hilbert de L².
6. **M5.3 — DTFT:** para secuencias generales ℓ², la transformada es una clase L² periódica, no necesariamente continua. La continuidad exige regularidad adicional, por ejemplo ℓ¹.
7. **M8.1 — mapeo exponencial:** `z=e^{sT_s}` es localmente conforme pero periódico/no inyectivo globalmente. No confundir con la transformación bilineal de Möbius.
8. **Nautilus:** M7.1–M7.4 nombran máscaras PNG que no están en el árbol Git inspeccionado. Hasta versionar máscaras/contornos/coeficientes y sus checksums, las medidas permanecen reportadas, no reproducidas independientemente.
9. **M11.3 está sobrecargado** con cinco contextos de aplicación; dividirlo o demostrar que todos responden a una misma herramienta matemática.
10. **Metraje:** los 4 min de demos no están desglosados por plano. Los 2 min de transición se describen como 10 s por cambio entre 12 escenas; hay 11 fronteras internas (110 s), por lo que deben identificarse los 10 s restantes (por ejemplo, apertura/cierre) o corregirse el subtotal.
11. **Producción sonora y referencias:** faltan diseño de sonido/sonificación por plano, timecodes y referencias bibliográficas completas/páginas/DOI para cada afirmación.
12. **M3.4:** precisar la región de convergencia de H(s) antes de presentar e^{st} como autofunción LTI.
13. **M9.6 y M11.3:** justificar el hilo matemático o dividir las agrupaciones de aplicaciones heterogéneas.
14. **M10.6:** moderar la afirmación de holografía OAM “sin difracción”; formularla bajo las condiciones del trabajo citado.
15. **M11.1:** “sin restricción CFL” no equivale a paso temporal arbitrario; distinguir estabilidad, precisión y coste.
16. **M12.2:** la locución afirma cobertura de 61 fuentes; la bibliografía impresa en pp. 23–24 es abreviada y no permite verificar por sí sola las 61 referencias ni las páginas de cada afirmación.

## Qué contiene el shot list

- Una fila por plano (52 filas), con acto/escena, título, trazabilidad, categorías epistemológicas, visualización, ecuaciones/datos, locución íntegra, recuentos, tiempos teóricos de locución a 130/140/145/150 pal/min, assets citados y banderas de revisión.
- Los campos de sonorización, demos, transiciones y timecodes quedan vacíos o explícitamente `TBD`; el PDF no define esos valores por plano.
- No se ha asignado clase 2D/3D ni se ha afirmado que ningún plano esté implementado o renderizado.

## Referencia de inspección visual

- Páginas 1–2: portada, inventario, porcentajes y auditoría de metraje.
- Páginas 3–4: matriz v2→v4 y discrepancias de mapeo.
- Páginas 5–22: fichas de los 52 planos.
- Páginas 23–24: resumen de duración y listado bibliográfico/activos; no constituye un registro bibliográfico completo de 61 fuentes.
- Las 24 páginas se renderizaron e inspeccionaron en conjunto; no se detectaron recortes evidentes ni solapamientos de texto. La composición de páginas 23–24 conserva bastante espacio blanco, pero es legible.


## Automated source-manifest validation

The V4 JSON manifest is checked by `production/manim/validate_v4_production_manifest.py`. The validator checks unique shot IDs, act/scene counts, the 5,915-word whitespace count, per-shot word counts, the four published runtime calculations, the four-plan Nautilus scope, and the fact that per-shot demos, transitions, timecodes and render approval remain unresolved. CI runs this validator and its tests. A PASS confirms transcription structure and arithmetic only; it is not scientific, visual or production approval.
