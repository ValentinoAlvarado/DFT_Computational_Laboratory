# DFT-STUDIO — Storyboard de película científica integral

**Duración objetivo:** 30:00 exactos · **48 clips** · **8 capítulos** · **37,5 s por clip**.
**Salida:** 1920×1080, 60 fps, H.264.

La producción sigue el corpus de NotebookLM. Las ampliaciones teóricas y las lagunas se declaran; no se atribuyen datos originales cuando no están disponibles.

## Capítulo 01 — Fundamentos matemáticos y espacios de señales (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C01_01 | Señales como elementos de espacios funcionales | Fundamento curricular; desarrollo formal complementario. Syllabus EE410; Fourier.pdf; auditoría NotebookLM 2026-12-04 |
| C01_02 | Producto interno, ortogonalidad y Cauchy–Schwarz | Fundamento curricular y demostración matemática. Syllabus EE410; Fourier.pdf; espacios L² desarrollados en NotebookLM |
| C01_03 | Series de Fourier como proyección ortogonal | Fundamento analítico; ampliación desde Fourier.pdf y syllabus. Fourier.pdf; Syllabus EE410; Hilbert y Parseval en NotebookLM |
| C01_04 | De la serie de Fourier a la transformada continua | Desarrollo teórico formal; hipótesis de convergencia necesarias. Syllabus EE410; Fourier.pdf; Oppenheim & Schafer citados en el syllabus |
| C01_05 | Muestreo, réplicas espectrales y aliasing | Extensión formal identificada como laguna del corpus. Syllabus EE410; auditoría de vacíos NotebookLM 2026-11-21 |
| C01_06 | DTFT, DFT y rejilla espectral | Resultado central del corpus y del syllabus. Power quality assessment...; Gao et al. (2022); Syllabus EE410 |

## Capítulo 02 — Teoremas estructurales de la DFT (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C02_01 | Raíces de la unidad y suma geométrica | Teorema matemático; prueba explícita desarrollada. Recovering Missing Data in Coherent Diffraction Imaging; Power quality assessment... |
| C02_02 | Matriz DFT, Vandermonde y unitariedad | Teorema explícito en fuentes del corpus. Barmherzig et al. (2020), Recovering Missing Data in Coherent Diffraction Imaging |
| C02_03 | Parseval–Plancherel: conservación de energía | Teorema explícito en el corpus. Improved bounds for eigenvalues of prolate spheroidal wave functions; Wu & Li (2026) |
| C02_04 | Matrices circulantes y diagonalización de Fourier | Derivación complementaria; laguna señalada por NotebookLM. Fourier.pdf; auditoría NotebookLM; Davis, Circulant Matrices citado como ampliación |
| C02_05 | Convolución circular, lineal y procesamiento por bloques | Teorema derivado y desarrollo adicional del syllabus. Representation of solution for fractional damped heat and wave equation...; Fourier.pdf; Oppenheim & Schafer |
| C02_06 | Wiener–Khinchin: autocorrelación y PSD | Resultado utilizado por fuentes de CDI y análisis espectral. Barmherzig et al. (2020); literatura PSD del corpus |

## Capítulo 03 — Algoritmos rápidos y análisis espectral (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C03_01 | Cooley–Tukey: descomposición DIT radix-2 | Descomposición radix-2 documentada en el corpus. Power quality assessment...; Increasing the Speed of Multiscale Signal Analysis... |
| C03_02 | Complejidad, operaciones y arquitectura FFT | Radix-2 documentada; otros algoritmos son lagunas del corpus. Power quality assessment...; auditoría FFT NotebookLM 2026-11-21 |
| C03_03 | Fuga espectral y desviación fraccionaria off-bin | Derivación analítica en Makowski & Victor. Makowski & Victor (2021), DOI 10.1063/5.0043325 |
| C03_04 | Ventanas, lóbulos laterales y ENBW | Ventanas documentadas; tabla analítica completa es laguna. Harris (1978) citado en NotebookLM; artículos de EEG y análisis espectral |
| C03_05 | Slepian y secuencias DPSS | Operador prolata y DPSS aparecen en el corpus. Improved bounds for eigenvalues of prolate spheroidal wave functions and DPSS |
| C03_06 | Periodograma, Welch, STFT e incertidumbre | Welch y STFT documentados; pruebas estadísticas son lagunas. Welch (1967), DOI 10.1109/TAU.1967.1161901; Separation characteristics...; QFT spectral analysis... |

## Capítulo 04 — Ingeniería eléctrica, máquinas y dinámica (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C04_01 | Micro-red naval: armónicos, interarmónicos y THD | S1 simulación; R2 reimplementación de campo; binarios no adjuntos. Terriche et al. (2022), Applied Energy 307, DOI 10.1016/j.apenergy.2021.118151 |
| C04_02 | ST-FFT y estimación de frecuencia con Hankel | S1 sintético; R2 reimplementación de registros de campo. Terriche et al. (2022), ecuación 15 y figuras 5, 6, 11, 13, 14 |
| C04_03 | Tres MAF en cascada y seguimiento L-TPAS | S1: simulación sintética con parámetros publicados. Terriche et al. (2022), ecuaciones 19–24 y figuras 5–7 |
| C04_04 | Generador síncrono y sensores FBG | Aplicación documentada; reproducción sujeta a materiales disponibles. Dureck et al. (2025), Frequency-Domain Attribute Learning of FBG Signals for Synchronous Generator Mode Analysis |
| C04_05 | Accionamiento directo y resonancias mecánicas | R2: reimplementación verificable con parámetros publicados. Łuczak (2021), DOI 10.3390/en14217190 |
| C04_06 | Espectros de carretera y suspensiones semiactivas | R2 y simulación numérica; reproducibilidad depende de fuentes. Qiu & Jettanasen (2026), DOI 10.3390/computation14020036; Wang et al. (2026), DOI 10.1016/j.ymssp.2025.113600 |

## Capítulo 05 — Física de plasmas, neurociencia y diagnóstico (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C05_01 | Tokamak DIII-D y polarimetría MSE | S1 sintético; R2 para reimplementar disparos DIII-D; PMT crudos no adjuntos. Makowski & Victor (2021), DOI 10.1063/5.0043325 |
| C05_02 | QFT y diagnóstico cuaterniónico de cojinetes | S1 sintético; R2 reimplementación del banco de pruebas. Egole Rikam, Bitjoka & Nketsa (2022), DOI 10.1016/j.ymssp.2021.108656 |
| C05_03 | BCI-SSVEP: EEG y clasificación espectral | R2: reimplementación usando benchmark BETA. Gao et al. (2022), DOI 10.3389/fnhum.2022.815163 |
| C05_04 | PSD de 1 bit y cuantización estocástica | S1: señales sintéticas publicadas. Yakimov (2021), Digital Spectral Analysis by Binary-Sign Stochastic Quantization |
| C05_05 | PSD EEG y ritmos neurofisiológicos | Aplicación documentada; reproducibilidad depende del dataset. EEG Power Spectral Analysis...; SSVEP BCI corpus |
| C05_06 | Separación tiempo–frecuencia en comunicación eólica | Aplicación documentada; acceso a datos requiere verificación. Wan et al. (2020), Separation characteristics between time domain and frequency domain of wireless power communication signal in wind farm |

## Capítulo 06 — Radar, imagen médica, óptica y reconstrucción (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C06_01 | MIMO-SAR 3D a 0,1 THz | Reimplementación desde parámetros; datos originales no adjuntos. Gao et al. (2020), Image reconstruction algorithm based on frequency-wavenumber decoupling for 3D MIMO-SAR imaging |
| C06_02 | Tomografía de difracción en campo cercano | Método publicado; validación según datos y figuras disponibles. Ren, Wang & Burkholder (2019), DOI 10.1109/LAWP.2019.2939476 |
| C06_03 | CDI: recuperación bajo el beamstop | Método documentado; datos y código deben verificarse. Barmherzig et al. (2020), Recovering Missing Data in Coherent Diffraction Imaging |
| C06_04 | Reconstrucción paralela fMRI mediante GRAPPA | Preprint; código y datos pendientes de auditoría. Sakitis & Rowe (2024), A Bayesian Approach to GRAPPA Parallel fMRI Image Reconstruction |
| C06_05 | RASM: espectro angular óptico remuestreado | S1: simulación sintética. Wu & Li (2026), Optics Communications 618, DOI 10.1016/j.optcom.2026.133503 |
| C06_06 | Difracción fuera de eje y gridding no uniforme | Métodos documentados; replicación según las condiciones de cada artículo. Wei et al. (2023), DOI 10.1364/OPTICA.490223; Feng & Li et al. (2014), DOI 10.1109/LGRS.2014.2335413 |

## Capítulo 07 — EDP, ondas y geometría espectral (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C07_01 | NLSE y solitones mediante Split-Step FFT | S1: simulación sintética con parámetros del método. On the Analytical and Numerical Solutions of the One-Dimensional Nonlinear Schrödinger Equation; A constructive low-regularity integrator... |
| C07_02 | Integradores de baja regularidad para NLS | Método documentado; reproducibilidad según artículo. Bai, Li & Wu, A constructive low-regularity integrator for 1D cubic NLS |
| C07_03 | Schrödinger con masa espacial variable | Tema documentado; fórmula completa debe trazarse al artículo. Gao, Mayfield & Luo (2023), TDSE con masa dependiente de la posición |
| C07_04 | Maxwell en metamateriales: campos y dispersión | Contexto físico relacionado; transformada específica por confirmar. Cassier et al. (2021), Maxwell metamaterials, según inventario del cuaderno |
| C07_05 | Estabilidad de von Neumann en esquemas hiperbólicos | Análisis del artículo; no reclasificar como Transformada Z. Atanasova, Cheresharov & Georgiev (2025), DOI 10.3390/math13172840 |
| C07_06 | Fourier sobre grafos y concentración espectral | Eje de investigación documentado; distinguir evidencia e inferencia. Chan et al.; Improved bounds for eigenvalues of prolate spheroidal wave functions and DPSS |

## Capítulo 08 — Transformada Z, sistemas LTI y control discreto (03:45)

| Clip | Tema | Evidencia y fuente |
|---|---|---|
| C08_01 | Transformada Z bilateral y región de convergencia | Formalización del syllabus; desarrollo especializado ausente en papers. Syllabus EE410; Fourier.pdf; auditoría NotebookLM 2026-12-04 |
| C08_02 | Transformada Z inversa y teorema de residuos | Derivación complementaria desde Fourier.pdf y teoría de residuos. Fourier.pdf; Syllabus EE410; laguna Z de NotebookLM |
| C08_03 | Polos, ceros, causalidad y estabilidad BIBO | Teorema formalizado en syllabus y auditoría NotebookLM. Fourier.pdf; Syllabus EE410; segunda auditoría NotebookLM |
| C08_04 | MAF FIR y muescas armónicas navales | S1: simulación sintética con topología publicada. Terriche et al. (2022), DOI 10.1016/j.apenergy.2021.118151 |
| C08_05 | Identificación racional del accionamiento directo | R2: reimplementación verificable a partir de parámetros. Łuczak (2021), DOI 10.3390/en14217190; catálogo Z NotebookLM |
| C08_06 | Control semiactivo, bilineal y pre-warping | MAF R2; diseño bilineal: desarrollo formal complementario. Wang et al. (2026), DOI 10.1016/j.ymssp.2025.113600; Syllabus EE410; NotebookLM |

## Criterios

- Cada clip contiene título, visualización, ecuación, tres beats explicativos y cierre.
- Los clips se renderizan de manera independiente y se ensamblan en orden.
- 48 × 37,5 s = 1800 s.
- DFT, FFT, DTFT, QFT, GFT y Transformada Z permanecen diferenciadas.
- S1 identifica simulación sintética; R2 identifica reimplementación verificable.
- Los vacíos documentales se señalan. No se presentan como resultados de los papers.
- El MP4 no contiene voz sintética; se entrega guion de narración sincronizado.
