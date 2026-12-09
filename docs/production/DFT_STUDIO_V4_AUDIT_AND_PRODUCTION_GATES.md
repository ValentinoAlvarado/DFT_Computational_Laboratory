# DFT-STUDIO — Auditoría y puertas de producción del guion maestro V4.3

**Fuente activa:** `DFT-STUDIO_Guion_Definitivo_v4_3.pdf` (23 páginas).  
**SHA-256:** `5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93`  
**Estado:** transcripción estructurada y auditoría preliminar; NO es aprobación científica, narrativa ni audiovisual.

## Inventario comprobado

- 52 encabezados `M#.#`, 52 IDs únicos; 6 actos y 12 escenas.
- Planes por acto: 9 en Acto 1, 7 en Acto 2, 9 en Acto 3, 8 en Acto 4, 16 en Acto 5, 3 en Acto 6.
- Nautilus: M7.1–M7.4, cuatro planos (7.7% del inventario); queda como ejemplo geométrico de epiciclos, no como protagonista.

## Conteo de locución y duración

- Declarado en portada/auditoría del PDF: **6,222 palabras**.
- Conteo reproducible de los 52 bloques `Locución:` por separación de espacios: **6,012 palabras**, coincidente con el total declarado en el PDF.
- Un tokenizador léxico Unicode devuelve **6,093 unidades** porque segmenta de otra forma números, símbolos y compuestos; no es un recuento editorial comparable.
- El recuento por separación de espacios se usa como métrica editorial reproducible; el total extraído se contrasta con las 6,012 palabras declaradas.

| Ritmo | Locución extraída | + 4 min demos + 2 min transiciones |
|---:|---:|---:|
| 130 pal/min | 46:15 | 52:15 |
| 140 pal/min | 42:57 | 48:57 |
| 145 pal/min | 41:28 | 47:28 |
| 150 pal/min | 40:05 | 46:05 |

El PDF declara 120 s como 10 s por cambio entre 12 escenas. Hay 11 fronteras internas entre escenas; faltan por asignar 10 s (por ejemplo, apertura/cierre) o ajustar el subtotal a 110 s.

Para 42:00 totales manteniendo 6:00 no locutados, quedan 36:00 de voz. El objetivo aproximado de palabras y el recorte desde el conteo por espacios serían:

| Ritmo | Palabras objetivo (36 min) | Recorte desde conteo extraído |
|---:|---:|---:|
| 130 pal/min | 4,680 | 1,332 |
| 140 pal/min | 5,040 | 972 |
| 145 pal/min | 5,220 | 792 |
| 150 pal/min | 5,400 | 612 |

No recomiendo aplicar ese recorte antes de grabar una lectura cronometrada y asignar las demostraciones a planos concretos. A 145 pal/min el recorte calculado es 792 palabras; a 140 pal/min, 972; a 150 pal/min, 612.

## Inconsistencias y puertas de revisión

1. **Trazabilidad no equivale a verificación completa:** el guion reconoce lagunas del corpus y datos del usuario. Mantener la distinción entre fuente del cuaderno, teoría externa y datos aportados.
2. **Delta de inventario mal explicado:** las altas explícitas y desdoblamientos de la matriz implican nueve IDs nuevos; la condensación del Nautilus elimina seis. El neto es +3 (49 → 52), pero el texto habla de siete planos técnicos añadidos. Publicar una tabla puente que explique cada alta, split y fusión.
3. **Trazabilidad del bloque 4.3 inconsistente:** la matriz agrupa v2 `4.3` → M4.1–M4.3; las fichas citan `4.3a`, `4.3b`, `4.3c`. Resolver con los encabezados reales del PDF v2 y documentar cualquier ID creado editorialmente.
4. **M1.1 — actualizado en V4.3:** separa modos espaciales Dirichlet y armónicos temporales, fija energía por período y aplica el factor T₀ en Parseval. El bloque sigue siendo un puente pedagógico externo al corpus para la ecuación del calor.
5. **M1.4 — tasa de error:** la convergencia L² para todo L² sigue la completitud de la base; la tasa cuadrática O(1/N) requiere hipótesis adicionales de regularidad a trozos con saltos. La cota esencial debe mantener |Δ|/2.
6. **M2.1 — espacios funcionales:** L¹ no es un espacio de Hilbert en general. Enmarcar como integrabilidad L¹ frente a energía L² y estructura de Hilbert de L².
7. **M2.3 — potencia:** la integral de tensión al cuadrado dividida por R sobre un período es energía disipada; la potencia media requiere dividir entre T₀.
8. **M2.5 — epiciclos:** una señal compleja no fuerza |c₊ₖ| ≠ |c₋ₖ|; la elipse no degenerada es un caso particular de par armónico.
9. **M3.1–M3.3:** diferenciar transformada de Fourier y densidad espectral de energía; no confundir no pertenencia a L¹ con divergencia de integral impropia; declarar hipótesis o sentido distribucional para derivación e integración.
10. **M3.4:** precisar región de convergencia de H(s) antes de presentar e^{st} como autofunción LTI.
11. **M4.1–M4.2:** limitar la interpretación del residuo a la contribución del polo; especificar orientación/lado de indentación y condiciones del lema de Jordan.
12. **M4.3:** contraste bibliográfico pendiente entre la referencia Wave Motion 132:103421 y el fenómeno acústico GEM/SEM descrito; verificar también la ecuación y los 18 polos.
13. **M5.3:** para secuencias generales ℓ², la DTFT es una clase L² periódica, no necesariamente continua. La continuidad exige regularidad adicional, por ejemplo ℓ¹.
14. **M8.1:** `z=e^{sT_s}` es localmente conforme pero periódico/no inyectivo globalmente. No confundir con la transformación bilineal de Möbius.
15. **Nautilus:** M7.1–M7.4 nombran máscaras PNG que no están en el árbol Git inspeccionado. Hasta versionar máscaras/contornos/coeficientes y sus checksums, las medidas permanecen reportadas, no reproducidas independientemente.
16. **M11.3 está sobrecargado** con cinco contextos de aplicación; dividirlo o demostrar que todos responden a una misma herramienta matemática.
17. **Metraje:** los 4 min de demos no están desglosados por plano. Los 2 min de transición se describen como 10 s por cambio entre 12 escenas; hay 11 fronteras internas (110 s), por lo que deben identificarse los 10 s restantes (por ejemplo, apertura/cierre) o corregirse el subtotal.
18. **Producción sonora y referencias:** faltan diseño de sonido/sonificación por plano, timecodes y referencias bibliográficas completas/páginas/DOI para cada afirmación.
19. **M9.6 y M11.3:** justificar el hilo matemático o dividir las agrupaciones de aplicaciones heterogéneas.
20. **M10.6:** moderar la afirmación de holografía OAM “sin difracción”; formularla bajo las condiciones del trabajo citado.
21. **M11.1:** “sin restricción CFL” no equivale a paso temporal arbitrario; distinguir estabilidad, precisión y coste.
22. **M12.2:** la locución afirma cobertura de 61 fuentes; la bibliografía impresa en las páginas finales es abreviada y no permite verificar por sí sola las 61 referencias ni las páginas de cada afirmación.

## Qué contiene el shot list

- Una fila por plano (52 filas), con acto/escena, título, trazabilidad, categorías epistemológicas, visualización, ecuaciones/datos, locución íntegra, recuentos, tiempos teóricos de locución a 130/140/145/150 pal/min, assets citados y banderas de revisión.
- Los campos de sonorización, demos, transiciones y timecodes quedan vacíos o explícitamente `TBD`; el PDF no define esos valores por plano.
- M1.1–M1.4, M2.1, M2.2, M2.4, M5.1 y M5.2 tienen clase `MANIM_2D_ANALYTICAL` y fuente Manim implementada; su render de preview, QA visual y aprobación científica siguen pendientes. Los otros 43 planos permanecen sin clase/implementación asignada.

## Referencia de inspección visual

- Páginas 1–2: portada, inventario, porcentajes y auditoría de metraje.
- Páginas 2–3: matriz v2→V4.2 y discrepancias de mapeo.
- Páginas 4–20: fichas de los 52 planos.
- Página 21: duración y resumen de fuentes/activos; la lista abreviada no constituye un registro bibliográfico completo de todas las afirmaciones.
- Se inspeccionaron páginas 1–3 y 4–5, además de extraer el texto completo para inventario y recuento. La inspección visual integral página por página queda como control pendiente.

## Estado de implementación Manim V4.2 — 9 de 52 planos

Con fuente de escena implementada (estado de manifiesto `MANIM_SOURCE_IMPLEMENTED`, no equivalente a render aprobado):

- M1.1–M1.4: ecuación del calor, fasores conjugados, Gibbs y normas funcionales.
- M2.1, M2.2 y M2.4: espacios L¹/L², proyección ortogonal y cadena de fasores.
- M5.1 y M5.2: muestreo ideal/replicación espectral y aliasing/reconstrucción sinc.

Los otros 43 planos permanecen pendientes de implementación. El workflow `.github/workflows/v4-scenes.yml` ejecuta Ruff, pruebas numéricas, validación del manifiesto y previews de baja calidad para estos nueve IDs. Un preview no sustituye QA visual; cada plano conserva `PREVIEW_RENDER_PENDING`, `VISUAL_QA_PENDING` y `SCIENTIFIC_APPROVAL_PENDING` hasta completar esas etapas.

M5.1 usa un ejemplo finito para visualizar las réplicas, mientras que las ecuaciones de la ficha describen el peine ideal en sentido distribucional. M5.2 ilustra la indistinguibilidad de 7 kHz y 3 kHz a 10 kHz: el filtrado anti-alias debe ocurrir antes del muestreo y la interpolación sinc posterior no recupera información ya plegada.
