# Fichas de trabajo V4.4 — Actos V y VI (M11.1–M12.3)

**Fuente de transcripción:** `DFT-STUDIO_Guion_Definitivo_v4_3.pdf`  
**SHA-256:** `5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93`  
**Base de contraste:** informe NotebookLM M9.1–M12.3 recibido el 9 de diciembre de 2026.  
**Estado:** capa de trabajo V4.4; las narraciones originales V4.3 siguen conservadas en el manifiesto.

---

## M11.1 — NLSE, TDSE y difusión fraccionaria

**Dictamen:** correcto con matices.

**Visualización corregida:** mantener tres paneles independientes: (1) solitón de NLSE cúbica en dominio acotado con condiciones de Neumann e integrador de baja regularidad H¹/Littlewood–Paley; (2) propagador TDSE con masa variable en dominio acotado y capas perfectamente adaptadas (PML), con subespacios Krylov/WKBJ; (3) evolución en retícula infinita ℓᵖ(ℤ) mediante subordinación y álgebras de Banach.

**Corrección conceptual:** «sin CFL» significa que el integrador no requiere la restricción parabólica de paso temporal τ~h² al integrar exactamente el propagador lineal exp(i t ∂²x). No implica que cualquier paso temporal sea válido ni que desaparezcan las restricciones de precisión o coste. Para el TDSE de masa variable, mencionar explícitamente las PML.

**Locución propuesta:** «Para la NLSE cúbica bajo condiciones de Neumann, Bai, Li y Wu construyeron un integrador de baja regularidad en H¹ con descomposición diádica de Littlewood–Paley y costo O(N log N). La ausencia de una condición CFL significa que el paso temporal no queda sometido a la restricción parabólica τ~h²; no elimina las exigencias de precisión. En un problema distinto, Gao, Mayfield y Luo trataron la ecuación de Schrödinger dependiente del tiempo con masa efectiva variable en un dominio acotado mediante subespacios de Krylov, propagadores WKBJ y capas PML. En retículas infinitas ℓᵖ(ℤ), González-Camus desarrolla ecuaciones fraccionarias mediante subordinación y álgebras de Banach.»

## M11.2 — Drude y estabilidad de von Neumann

**Dictamen:** correcto según el informe.

**Visualización:** conservar interfaz vacío–metamaterial con razones críticas de permitividad/permeabilidad y crecimiento lineal de amplitud; en paralelo, factor de amplificación G(ξ) en ξ∈[−π,π] y umbral de estabilidad.

**Ecuaciones y datos:** caso crítico Ωe=Ωm, |λ|=Ωp=Ωe/√2, autovalor embebido de multiplicidad infinita. Para el esquema hiperbólico de orden (2,2), usar h=Cτ, γ=c²τ²/h² y ρ(G(ξ))≤1 si y solo si σ≥1/4−1/(4γ). No confundir estabilidad espacial en ξ con localización de polos temporales en el plano z.

**Locución propuesta:** «En el caso crítico de una interfaz de Drude, con las frecuencias de plasma eléctrica y magnética coincidentes, aparece un autovalor embebido de multiplicidad infinita y la amplitud plasmónica puede crecer linealmente en el tiempo. Por separado, para un esquema de diferencias finitas de orden dos en espacio y tiempo, el análisis de von Neumann estudia el radio espectral del factor de amplificación G(ξ). El umbral σ≥1/4−1/(4γ) expresa una condición de estabilidad del modo espacial; no es una condición sobre los polos temporales de la transformada Z.»

## M11.3 — Residuos en cuatro problemas físicos distintos

**Dictamen:** correcto con matiz; las citas estaban incompletas. No presentar las cuatro cápsulas como si derivaran de un solo operador.

**Visualización:** cuatro cápsulas independientes, cada una con su geometría y ecuación: (1) mesa vibratoria subacuática: polos reales propagantes y polos imaginarios evanescentes; (2) cascarón cilíndrico de Flügge con ecuación característica de orden ocho; (3) viga infinita sobre fundación Pasternak y velocidad crítica; (4) motor lineal de inducción SLIM cuasi-3D con Fourier espacial. La referencia a grafos estrella y variedades armónicas debe quedar como una quinta extensión breve o retirarse de la locución si no se amplía el tiempo.

**Datos y citas que deben incorporarse a la ficha/referencias:**
- Mesa subacuática: Yan et al. (2025), Ocean Engineering 342:122808, ecuación (14), polos ±k y ±i k_n.
- Cascarón Flügge: Tan et al.; ecuación característica de orden ocho, Apéndice C. Completar referencia bibliográfica antes de cierre.
- Viga Pasternak: Shi et al. (2026), Soil Dynamics and Earthquake Engineering 200:109767, v_cr,ex=v_cr sqrt(1+η_P−η_N).
- SLIM: Lv, Zhou & Zeng (2021), IEEE TIE; completar metadatos bibliográficos.
- Grafo estrella: Arepova et al. (2023), Mathematics 11:4234.
- Variedades armónicas: Brammen (2024), Journal of Geometric Analysis 34:33.

**Locución propuesta:** «La transformada de Fourier y el cálculo de residuos aparecen en problemas de mecánica e hidrodinámica con estructuras matemáticas diferentes. En la mesa subacuática estudiada por Yan y colaboradores, los polos reales de la relación de dispersión generan ondas propagantes que satisfacen la condición de radiación, mientras los polos imaginarios producen modos evanescentes. En otro problema, la ecuación característica de orden ocho del cascarón de Flügge permite estudiar grietas mediante sus raíces. La viga sobre fundación Pasternak y el motor lineal SLIM requieren, respectivamente, su propia condición de velocidad crítica y su formulación espectral espacial. Estas aplicaciones comparten el uso de transformadas y polos, no un único modelo físico.»

## M11.4 — GFT/GHT en grafos dirigidos

**Dictamen:** correcto con matiz.

**Visualización corregida:** conservar roseta y red urbana. Distinguir el grafo original de 1 970 aristas del resultado con 252 aristas dirigidas añadidas mediante perturbación iterativa heurística. No llamar a esas 252 aristas un mínimo global demostrado.

**Ecuaciones:** A'=UΛU⁻¹, x̂=U⁻¹x, Ĥ[k,k]=−j sgn(Im λ_k), x̃=U(I+jĤ)x̂. Usar consistentemente j como unidad imaginaria en el filtro de Hilbert de grafos. El procedimiento de adición de aristas sigue un algoritmo iterativo de Seifert & Püschel; la minimalidad es heurística/de rango uno, no una optimalidad global probada.

**Locución propuesta:** «En un grafo dirigido, la matriz de adyacencia puede ser no normal y presentar bloques de Jordan, lo que dificulta definir una fase espectral mediante diagonalización ordinaria. Chan, Cionca y Van De Ville muestran una construcción de cubierta de ciclos para recuperar una representación diagonalizable. En el ejemplo de Midtown Manhattan se añaden 252 aristas a una red de 1 970; ese número corresponde al resultado del procedimiento iterativo heurístico descrito, no a un mínimo global certificado. El filtro de Hilbert espectral usa el multiplicador −j sgn(Im λ_k).»

## M12.1 — Incertidumbre y concentración espectral 2D

**Dictamen:** correcto con matiz.

**Visualización:** conservar elipse tiempo–frecuencia y dominios compactos no convexos E,F⊂ℝᵈ. Mostrar que las cotas de Marceca et al. requieren d≥2 y fronteras máximimamente Ahlfors regulares; no generalizar a dominios arbitrarios con cualquier frontera. Marcar Gabor–Heisenberg como [LAGUNA DEL CORPUS]/teoría externa.

**Ecuaciones:** σ_t σ_ω≥1/2, σ_t σ_f≥1/(4π). Para Marceca, Romero & Speckbacher (2024), ARMA 248:35, citar Teoremas 1.1–1.3 y la dependencia de la cota en |∂E|·|∂F| con factores polilogarítmicos, bajo las condiciones regulares indicadas.

**Locución propuesta:** «El principio de incertidumbre de Gabor–Heisenberg establece que el producto de las desviaciones estándar temporal y angular no puede ser menor que un medio; la igualdad corresponde a pulsos gaussianos. Esta desigualdad clásica se incorpora como marco externo al corpus. En una dirección distinta, Marceca, Romero y Speckbacher obtienen cotas no asintóticas de concentración para dominios compactos, incluso no convexos, bajo condiciones geométricas precisas: dimensión al menos dos y fronteras máximimamente Ahlfors regulares. Por tanto, el resultado no se extiende sin hipótesis a cualquier frontera arbitraria.»

## M12.2 — Transparencia científica y lagunas del corpus

**Dictamen:** conteo 61 correcto; inventario de lagunas incompleto.

**Corrección:** conservar 57 PDFs + 4 imágenes reales = 61 recursos. Incorporar M8.2–M8.3 como lagunas parciales: las condiciones explícitas de ROC/BIBO, fase lineal FIR y minimalidad de realizaciones en espacio de estados no están desarrolladas de forma suficiente en el material EE-410 citado. Mantener separadas las fuentes primarias, los puentes clásicos y las mediciones reales del Nautilus.

**Locución propuesta:** «El inventario integra cincuenta y siete documentos PDF y cuatro imágenes reales. El cuaderno respalda numerosas propiedades de Fourier, LTI, DFT, FFT y STFT; aun así, algunas hipótesis de estabilidad y realización requieren teoría complementaria: ROC/BIBO en determinados sistemas racionales, simetría impulsional para fase lineal FIR y minimalidad en espacio de estados. Estas lagunas deben mostrarse como tales, sin confundir la ausencia de desarrollo en el corpus con la falsedad de los resultados.»

## M12.3 — Mapa final de representaciones

**Dictamen:** correcto con matices de dominio. No usar equivalencias ↔ incondicionales.

**Visualización corregida:** mapa con flechas etiquetadas por hipótesis:
- Plancherel: L²(ℝ) → L²(ℝ), con normalización unitaria 1/√(2π).
- DTFT: ℓ²(ℤ) ↔ L²([−π,π]) como clases periódicas; no implica continuidad puntual.
- Muestreo entre L²(ℝ) y ℓ²(ℤ): equivalencia solo bajo hipótesis de banda limitada (espacios de Paley–Wiener).
- DFT unitaria: U_N: ℂ^N → ℂ^N.
- DTFT–Transformada Z: conectar en el círculo |z|=1 solo si el círculo unitario pertenece a la región de convergencia (ROC).

**Locución propuesta:** «El mapa final no es una cadena de equivalencias sin condiciones. Plancherel extiende la transformada de Fourier como operador unitario, con su normalización, sobre L²(ℝ). La DTFT identifica secuencias de energía finita con clases L² periódicas, mientras la continuidad puntual requiere hipótesis adicionales, como pertenecer a ℓ¹. La equivalencia entre una señal continua y sus muestras necesita limitar la banda; la DFT unitaria opera en ℂ^N. Finalmente, la conexión entre DTFT y Transformada Z se toma sobre el círculo unitario únicamente cuando ese círculo está contenido en la ROC.»

---

## Puertas de aceptación M11–M12

1. Completar y validar las referencias faltantes de M11.3 antes del PDF final.
2. No interpretar «sin CFL» como paso temporal arbitrario.
3. No presentar las 252 aristas de M11.4 como mínimo global.
4. Especificar la regularidad de fronteras requerida en M12.1.
5. Añadir M8.2–M8.3 a las lagunas parciales del inventario M12.2.
6. Etiquetar las hipótesis de cada flecha en el mapa M12.3.
7. Fuente Manim, preview, QA visual y aprobación científica permanecen separadas.