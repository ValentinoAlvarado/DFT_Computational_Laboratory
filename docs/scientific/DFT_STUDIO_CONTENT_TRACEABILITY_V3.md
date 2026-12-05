# DFT-STUDIO — Matriz de trazabilidad de contenido V3

**Estado:** matriz inicial de exhaustividad temática; cada fuente debe completarse con página, ecuación, figura/tabla, resultado reproducible y plano cuando se abra el PDF primario.

## 1. Inventario y discrepancias

| Grupo | Archivo BibTeX | Registros |
|---|---|---:|
| A | A. Análisis complejo y residuos.bib | 6 |
| B | B. Análisis armónico y teoría espectral.bib | 5 |
| C | C. Ecuaciones diferenciales parciales.bib | 10 |
| D | D. Óptica y procesamiento de imágenes.bib | 20 |
| E | E. Procesamiento digital de señales y telecomunicaciones.bib | 14 |
| **Total observado** | | **55** |

La documentación histórica declara 57 PDFs. Deben localizarse dos registros o explicarse si el recuento mezcla artículos, libros y material docente. El PDF v2 declara 45 planos en portada, pero el cuerpo contiene 49 identificadores únicos. La diferencia exacta es de cuatro; conservar los 49. El workprint previo contiene 50 segmentos porque el build de Acto I añadió un segmento 3.3 sintético que no aparece en el PDF v2. No confundir segmentos de montaje con identificadores del guion.

## 2. Identificadores detallados del v2 — 49 únicos

- Acto I: 1.1, 1.2, 1.3, 1.4B, 2.1, 2.2, 2.3, 3.1, 3.2.
- Acto II: 4.1, 4.2, 4.3, 5.1, 5.2, 6.1, 6.2, 6.3, 6.4, 6.5.
- Acto III: 7.1, 7.1B, 7.2, 7.3, 7.3B, 7.3C, 7.4, 7.4B, 7.5B, 7.6.
- Acto IV: 8.1, 8.2, 8.3, 8.4.
- Acto V: 9.1, 9.2, 9.3B, 9.4, 9.5, 10.1, 10.2, 10.3, 10.4B, 10.5, 11.1, 11.2, 11.3B.
- Acto VI: 12.1, 12.2, 12.3.

## 3. Contenido V2 que debe mantenerse y rehacerse

| Acto | Contenido | Corrección exigida |
|---|---|---|
| I | calor; separación de variables; series; convergencia; Gibbs; L1/L2; proyección; Bessel/Parseval; fasores; epiciclos | Construir modos, espacios, proyección e identidades progresivamente |
| II | Fourier continua; Plancherel; distribuciones; residuos; muestreo; Nyquist; aliasing; DTFT/DFT/FFT; fuga; ventanas; Rayleigh; zero-padding; convolución; DPSS/Multitaper | Mostrar hipótesis, operadores, autovalores, resolución y error |
| III | Nautilus real; máscara/contorno; parametrización; centroide; tensores; ray-casting; Frenet; curvatura; DFT; coeficientes; epiciclos | Mantener la fuente y frontera 2D, no inventar volumen ni anatomía interna |
| IV | Transformada Z bilateral/unilateral; ROC; inversión; polos/ceros; causalidad; BIBO; FIR/IIR; bilineal; MAF | Desarrollo matemático sustancial; no reducirlo a cuatro gráficos |
| V | micro-redes; DIII-D/MSE; QFT; FBG; PMSM; EEG/SSVEP; PSD 1-bit; carretera/MR; fMRI; MIMO-SAR; FBP; CDI; RASM; NLSE/TDSE; Drude/Maxwell; von Neumann; GFT/GHT | Preservar aplicaciones y derivar los operadores que las sustentan |
| VI | Gabor–Heisenberg; Rayleigh; DPSS; CDI mal condicionado; lagunas; cierre orbital | Separar mecanismos matemáticos y recuperar temas NotebookLM |

## 4. Temas adicionales por bibliografía

### A — Análisis complejo y residuos
Expansiones de eigenfunciones generalizadas y singularidades en dispersión de ondas; motor de inducción lineal casi-3D; viga Pasternak bajo carga móvil; generación de ondas superficiales submarinas; wake-field de cavidades RF; vibración no lineal de cascarón cilíndrico agrietado.

### B — Análisis armónico y teoría espectral
Maxwell/metamaterial: absorción límite, amplitud límite y resonancia de interfaz; cotas de autovalores DPSS; Hilbert en grafos; calidad de potencia de micro-red naval; operadores de concentración de Fourier en dos dominios.

### C — Ecuaciones diferenciales parciales
Esquemas para EDP hiperbólicas; NLSE de baja regularidad con Neumann; onda desplazada en variedades armónicas; onda fraccionaria temporal; ECG denoising Schrödinger; soluciones analíticas/numéricas NLSE; calor/onda fraccionarios amortiguados en retícula infinita con subordination y álgebras de Banach; onda de Dirichlet en grafo estrella; fuentes puntuales de onda biharmónica con sensores dispersos; TDSE con masa efectiva dependiente de posición.

### D — Óptica y procesamiento de imágenes
Franjas Fraunhofer; PSF con desenfoque y función hipergeométrica confluyente; holoscopía/NFFT; espectro angular de muestreo mínimo para difracción fuera de eje; reconstrucción THz por compressed sensing/deconvolución; RASM; divisores binarios difractivos; gridding de radiometría de apertura no uniforme; MIMO-SAR 3D; reconstrucción interferométrica fotónica con deep learning; reconstrucción fotoacústica/Hotelling; back-projection de tomografía de microondas; CDI datos ausentes; Bayesian GRAPPA fMRI; interferometría punto-difracción; super-resolución por iluminación estructurada; Ge:Sb por XRD/EBSD; índice de refracción de lente por franjas; holografía OAM sin difracción; óptica IR de onda larga.

### E — DSP y telecomunicaciones
Identificación no lineal de accionamiento eléctrico; QFT y cojinetes; espectro de carretera; MSE/FFT; ZPFDCNN SSVEP; análisis multiescala en frecuencia; EEG inalámbrico de ganado; FBG/generador; comunicación de potencia inalámbrica en parque eólico; PSD EEG REM/NREM y apnea; interpolación frecuencial SAR (registro científico, no desarrollar operación de jamming); suspensión semiactiva; fabricación de rejillas por análisis de errores periódicos; periodogramas 1-bit de signo binario estocástico.

El catálogo exacto de 55 títulos, años y DOI está en el apéndice A del prompt maestro V3; los cinco .bib son la fuente maestra de metadatos.

## 5. NotebookLM y Heisenberg–Galois

Notas referidas: Vacío Silencioso (Módulo I), Silencio Absoluto (Módulo II), Silencio Interior (Módulo III). El usuario identificó expresamente el tema Heisenberg–Galois, que no aparece en el texto inspeccionado del v2 ni en los metadatos BibTeX. Recuperar la formulación exacta, fuente, hipótesis y conclusión desde NotebookLM. No inventar un teorema ni sustituirlo por analogía. Integrar todos los otros temas que aparezcan en las notas aunque no figuren en v2.

## 6. Controles matemáticos transversales

- convención Fourier/DFT, signo, normalización, unidades y bins;
- bin Nyquist único k=-2048 para N=4096 centrado;
- simetría conjugada solo para secuencias reales;
- selección por |c_k| distinta de truncamiento |k|≤K;
- Parseval/RMSE coherentes;
- centroide de frontera distinto del de área;
- perímetro crudo, simplificado y paso Δs no intercambiables;
- curvatura regularizada y singularidad cuando |z′|→0;
- Heisenberg, Rayleigh, DPSS y condicionamiento CDI distintos;
- DTFT de ℓ¹ frente a extensión ℓ² en sentido L²;
- zero-padding no aumenta la resolución física;
- matriz DFT no normalizada frente a unitaria F_N/√N;
- ROC, causalidad, inversión y BIBO en Transformada Z;
- FIR finito estable; fase lineal requiere simetría/antisimetría;
- von Neumann separada de BIBO;
- QFT: convención y lado de multiplicación;
- Multitaper condicionado por hipótesis.

## 7. Estado de producción

El workprint V2 tiene seis actos, 31:38, 1920×1080/24 fps, música/SFX provisional y no tiene voz grabada. No es máster aprobado. El manifiesto histórico declaraba 60 fps: verificar antes de definir el máster. El contacto V3 de 50 planos no está aprobado. El repositorio tiene Manim como extra cinema y workflow de CI; el contenedor actual carece de Manim/Blender/dvisvgm, pero CI instala esos componentes. No hay locución grabada ni autorización para voz sintética.

## 7. Integración del storyboard legado de 42 escenas

Se recuperó `DFT_STUDIO_FULL_FILM_BUILD/storyboard/FILM-0001_SCRIPT_ES.md`, `FILM-0001_49MIN_TIMELINE.csv` y `FILM-0001_SHOT_MANIFEST.json`. El paquete contiene 42 escenas `SCN-0001`–`SCN-0042`, con objetivos científicos, ecuaciones, cámara, escala, lente y transiciones.

Esta versión es material de continuidad, no la autoridad narrativa actual ni una obligación de duración de 49:00. El PDF v2 se mantiene como documento rector; el storyboard legado complementa pasos que v2 condensó y aporta la progresión didáctica que debe recuperarse: condiciones de contorno, separación de variables, modos, senos/cosenos, superposición, ortogonalidad, proyección de coeficientes, Euler, módulo/fase, etapas FFT y separación de errores de segmentación/simplificación/Fourier.

La correspondencia entre las 42 escenas legado y los 49 planos v2 está en `DFT_STUDIO_LEGACY_42_SCENE_INTEGRATION_V3.md`. Es una propuesta de integración, no una equivalencia automática. El reloj legado 49:00 queda como referencia histórica; V3 no fija duración artificial.

## 8. Transformada Z: capítulo matemático expandido

El desarrollo de Acto IV se amplía a once unidades: definición bilateral/unilateral, ROC y secuencias derecha/izquierda, propiedades y desplazamiento, inversión por contorno/residuos, sistemas LTI y ecuaciones en diferencias, polos/ceros y respuesta sobre círculo unitario, BIBO, FIR/IIR y fase lineal, transformada bilineal/prewarping, MAF en cascada y representación de espacio de estados.

El documento `DFT_STUDIO_Z_TRANSFORM_CHAPTER_V3.md` contiene definiciones, hipótesis y relaciones. Estas fórmulas se etiquetan como marco matemático estándar complementario cuando el artículo del corpus solo muestra la aplicación, no la derivación. El caso Terriche conserva la discrepancia 10/5/10 ms frente a 5/10/5 ms mientras se verifica el original íntegro.

## 9. Heisenberg–Galois: asunto pendiente con protocolo explícito

El usuario confirmó que NotebookLM había propuesto el tema Heisenberg–Galois. Se examinó el texto extraído de v2, las cinco bibliografías BibTeX y el storyboard legado de 42 escenas: no aparece formulación literal ni fuente que la sustente. Las tres notas de NotebookLM son mencionadas por nombre en la documentación, pero su contenido no está accesible como archivo de texto en el entorno actual.

La nota `DFT_STUDIO_HEISENBERG_GALOIS_RECOVERY_V3.md` fija el proceso de recuperación y las posibles rutas que deben comprobarse (incertidumbre en grupos finitos, dualidad de subgrupos/annihilators, Fourier sobre cuerpos finitos, grupo de Heisenberg/representaciones). No afirma que exista un teorema con ese nombre ni confunde grupo de Heisenberg con principio de incertidumbre. La formulación exacta y una fuente primaria son requisito previo para convertirlo en escena científica.