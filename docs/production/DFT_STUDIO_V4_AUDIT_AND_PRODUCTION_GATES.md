# DFT-STUDIO V4.3 — Auditoría y puertas de producción

**Fuente activa:** `DFT-STUDIO_Guion_Definitivo_v4_3.pdf` (23 páginas).  
**SHA-256:** `5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93`  
**Estado:** transcripción estructurada y auditoría científica en curso; no equivale a aprobación del guion ni del filme.

## Inventario y locución

- 6 actos, 12 escenas y 52 IDs únicos.
- Distribución por acto: 9 / 7 / 9 / 8 / 16 / 3.
- Locución verificada por separación de espacios en los 52 bloques: **6 222 palabras**.
- Reparto de palabras por acto: **1 178 / 899 / 1 027 / 1 003 / 1 795 / 320**.
- Nautilus: M7.1–M7.4, cuatro planos (7.7%); se conserva como ejemplo geométrico de epiciclos 2D, no como protagonista.
- La tabla de duración del PDF declara 53:52 a 130 pal/min, 50:27 a 140 pal/min y 47:29 a 150 pal/min, sumando seis minutos de demostraciones y transiciones. A 145 pal/min, el cálculo derivado es 48:55.
- Los seis minutos no están asignados por plano. Hay once fronteras entre doce escenas: a diez segundos por frontera se asignan 110 s; quedan otros diez segundos por identificar como apertura/cierre o por ajustar.

## Cambios científicos consolidados en V4.3

- **M2.3:** Parseval incorpora el factor (T_0); distingue energía eléctrica por período (E_R(T_0)) [J] y potencia media (P_R) [W].
- **M2.4–M2.5:** se declara la laguna de corpus y se distinguen el par complejo elíptico no degenerado, el segmento rotado degenerado y el caso real hermítico.
- **M3.1–M3.4:** se separan densidad espectral de amplitud y de energía; se precisan convergencia impropia/Plancherel, hipótesis operacionales y región de convergencia LTI.
- **M4.1–M4.3:** se añaden condiciones de Cauchy–Goursat y Jordan, signos por orientación de la muesca y la formulación matricial GEM/SEM atribuida a Wilks et al. (2025).

## Estado Manim

Diecisiete de 52 planos tienen fuente de escena registrada:

- M1.1–M1.4
- M2.1–M2.5
- M5.1–M5.3
- M6.1–M6.4 y M6.6

Los otros 35 planos siguen pendientes de implementación. Para los diecisiete planos implementados, preview, QA visual y aprobación científica siguen pendientes por separado. La presencia de una clase Manim no equivale a un MP4 inspeccionado ni a una aceptación científica.

## Puertas abiertas antes de V4.4

Las revisiones de NotebookLM han identificado problemas todavía presentes en V4.3, entre ellos M5.3 (DTFT en (ell^2)); la escena fuente ya separa la clase L² de la continuidad, pero falta incorporar la corrección en el texto V4.4, M6.6 (diagonal prolata y compromiso multitaper), M8.2–M8.4 (hipótesis de estabilidad, FIR/estados y arquitectura MAF), M9.1–M9.5, M10.1–M10.6 y precisiones en M11–M12.

La lista de correcciones, la prioridad y la formulación mínima propuesta están en:

`docs/production/DFT_STUDIO_V4_3_TO_V4_4_CORRECTION_REGISTER.md`

Ese registro no modifica silenciosamente el texto de V4.3. Las correcciones se deben aplicar al guion fuente, cotejar con las fuentes primarias y compilar como una sola V4.4.

## Reproducibilidad y release gates

- JSON/CSV: la prueba de paridad comprueba los 52 IDs, cada locución y el conteo por espacios.
- Manifiesto: el validador comprueba fuente, checksum, páginas, inventario, conteos, duración, cuatro planos Nautilus y cobertura parcial Manim.
- CI específica: Ruff, formato, tests numéricos, validación del manifiesto y previews de baja calidad.
- Los timecodes, asignación de demostraciones, sonido, locución grabada y QA visual siguen pendientes.
- PR #5 permanece draft. No se declara el filme completo renderizado ni aprobado.
