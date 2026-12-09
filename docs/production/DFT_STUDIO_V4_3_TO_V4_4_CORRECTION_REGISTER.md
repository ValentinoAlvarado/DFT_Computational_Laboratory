# Registro de correcciones científicas — V4.3 → V4.4

**Fuente activa:** `DFT-STUDIO_Guion_Definitivo_v4_3.pdf`  
**SHA-256:** `5c5309756ed7163ab9dddb68f54a6fbfe872df9b660226ad00c9e992dc7e3f93`  
**Estado:** V4.3 sincronizado en manifiesto; correcciones propuestas para V4.4, todavía no incorporadas al PDF maestro.

Este registro consolida los dictámenes proporcionados desde NotebookLM para M5.1–M8.4 y M9.1–M12.3. Mantiene separados el texto fuente, los hallazgos y las modificaciones propuestas. Las referencias y ubicaciones se deben volver a cotejar en los documentos primarios antes de dar una corrección por cerrada.

## 1. Correcciones de prioridad alta

| Plano | Hallazgo | Modificación propuesta para V4.4 |
|---|---|---|
| M9.1 | La locución atribuye a Matrix Pencil la solución a la fuga. El informe indica que el MPM tradicional degrada su resolución a baja frecuencia de muestreo y que Terriche propone S-TPAS/L-TPAS. | Distinguir el fallo del MPM tradicional y la solución de ST-FFT adaptada por autovalores; conservar como verificados (f_s=5,\mathrm{kHz}) y (T_W=0.02,\mathrm{s}); retirar (100,\mathrm{kHz}) y (0.025,\mathrm{s}) no localizados. |
| M9.2 | Se confunden (5,\mathrm{kHz}) de respuesta con (500,\mathrm{Hz}) de corte del lock-in y se atribuye una ventana Kaiser. | Indicar (f_r=f_s/M=5,\mathrm{kHz}), (M=100), corte analógico (500,\mathrm{Hz}), ventana rectangular/top-hat y corrección mediante núcleo sinc. Aclarar la condición (I_\pi=0) para la expresión indicada de \(\gamma\). |
| M9.3 | Falta el factor 2 en (S_3); (54,\mathrm{Hz}) no concuerda con (50\pm3.45,\mathrm{Hz}); AUC 0.98 no localizada. | Usar (S_3(f)=2\operatorname{Im}\{P_{uv}(f)\}); mostrar bandas (46.55) y (53.45,\mathrm{Hz}); retirar AUC salvo respaldo primario. |
| M9.4 | Se atribuyen 50 Hz y ventanas de 0.5 s al generador brasileño de 370 MVA. | Usar red de 60 Hz, segmentos de 1 min y distinguir sub-bandas de 50 Hz (2–500 Hz) y 2 Hz (2–21 Hz). |
| M9.5 | Se registra (f_s=500,\mathrm{Hz}), confundiendo el corte del filtro con el muestreo. | Usar \(\Delta t=100\,\mu s\), (f_s=10,\mathrm{kHz}); mantener 500 Hz como límite del chirp/corte del filtro. |
| M10.1 | Se etiqueta como resolución física la separación de estímulos 0.2/0.5 Hz; se atribuyen a bovinos 128 Hz y una banda/cita no localizada; la ecuación de Schrödinger se presenta como problema de autovalores. | Renombrar \(\Delta f_{estímulo}\); usar (f_s=100\,\mathrm{Hz}) para la fuente EEG bovina indicada; retirar datos/cita no localizados y mostrar la ecuación de Schrödinger dependiente del tiempo usada para generar wavelets. |
| M10.2 | La locución atribuye a Yakimov (2021) cálculo indirecto por autocorrelación binaria, que el informe identifica con un método previo de 2016. | Describir el cálculo directo con instantes de cruce por cero \(t_i^Z\) y transformadas analíticas de ventana \(H_{cos},H_{sin}\). |
| M10.3 | La PSD de aceleración usa (v) en lugar de (v^3); el rango 10–14 Hz no está localizado en la fuente citada. | Corregir a (P_{aa}(vn)=(2\pi n)^4v^3G_q(n)); retirar la banda no respaldada o citar el rango observado correcto con su figura. |
| M10.4 | Se atribuyen 3 s/TR y 982 s a Sakitis & Rowe. | Corregir a (TR=1\,\mathrm{s}), 510 repeticiones/510 s y 490 imágenes analizadas tras descartar 20 s. |
| M10.5 | Se atribuye a Gao et al. una fórmula monostática y mapeo Stolt que el artículo evita; se atribuye ADMM a Shang et al.; la cita Wang/Burkholder está mal formada. | Usar la relación bistática de la ecuación (16), explicar Taylor/desacoplamiento en lugar de Stolt, sustituir ADMM por l1-magic + IFD y corregir la autoría a Wang & Burkholder (2019). |
| M10.6 | Se afirma que OAM elimina la difracción mediante Hankel–Fourier; cifras RASM 70 dB/0.3 THz no localizadas. | Describir propagación casi invariante dentro de la profundidad de foco extendida (20 mm, 14×) mediante lente plana EDOF; retirar cifras RASM hasta localizarlas. |
| M5.3 | La locución afirma que toda secuencia \(\ell^2\) tiene DTFT continua. | Aclarar que para \(\ell^2(\mathbb Z)\) la DTFT se interpreta como clase \(L^2([−\pi,\pi])\), no necesariamente continua/puntual; continuidad, por ejemplo, bajo \(\ell^1\). Separar la secuencia periódica cuantizada (energía infinita) de una secuencia \(\ell^2\). |
| M6.6 | Falta el término diagonal de la matriz prolata y se afirma que multitaper no sacrifica resolución. | Añadir (B[n,n]=2W); explicar el compromiso entre semiancho de banda/resolución aproximada (2W) y menor varianza/fuga. |
| M8.3 | Se afirma que polos FIR en el origen garantizan fase lineal y se identifica sin hipótesis espectro de (A) con polos de (H(z)). | Aclarar que FIR estable no implica fase lineal: se requiere respuesta impulsional simétrica/antisimétrica. La coincidencia de polos y autovalores de (A) exige realización mínima. |
| M8.4 | Se coloca la cascada MAF dentro de un PLL/FLL y se mezclan niveles de atenuación. | Describir los MAF dentro de bloques ST-DFT y True-RMS sin PLL/FLL; distinguir muescas (<−190 dB) de lóbulos laterales (<−150 dB). |

## 2. Precisiones de prioridad media y baja

| Plano | Modificación propuesta |
|---|---|
| M5.2 | Etiquetar la interpolación sinc ideal como interpolador de soporte infinito y no causal; no presentarla como implementación causal. |
| M6.1 | Explicitar que muestrear la DTFT coincide con DFT de secuencia finita si el soporte es \(\{0,\ldots,N-1\}\); en general corresponde a la secuencia periodizada. Usar (k=1,\ldots,N-1) en la simetría y señalar bins DC/Nyquist reales cuando (N) es par. |
| M9.6 | Mencionar que ambos polos \(r_\pm\) intervienen en la suma de residuos; evaluar uno puede bastar por simetría conjugada. |
| M11.1 | Precisar que “sin CFL” elimina la restricción parabólica \(\tau\sim h^2\), no autoriza pasos temporales arbitrarios; mencionar PML en el caso TDSE descrito. |
| M11.3 | Completar citas de Tan et al. (Flügge), Shi et al. (2026, Pasternak), Lv et al. (2021, SLIM), Arepova et al. (2023, grafo estrella) y Brammen (2024, variedades). |
| M11.4 | Unificar el símbolo imaginario a (j) en el filtro de Hilbert y describir las 252 aristas como perturbación iterativa heurística, no mínimo global demostrado. |
| M12.1 | Añadir que las cotas citadas para dominios compactos no convexos requieren fronteras máximimamente Ahlfors regulares; mantener Gabor–Heisenberg etiquetado como teoría externa. |
| M12.2 | Añadir M8.2–M8.3 al inventario de lagunas parciales del corpus (ROC/BIBO, fase lineal FIR y minimalidad de realizaciones). |
| M12.3 | Condicionar las flechas del mapa final: muestreo \(L^2(\mathbb R)\to\ell^2(\mathbb Z)\) como equivalencia solo en espacios de banda limitada; DTFT–Z con círculo unitario dentro de ROC; DFT unitaria en \(\mathbb C^N\). |

## 3. Estado de implementación del repositorio

- **18 planos con fuente Manim:** M1.1–M1.4, M2.1–M2.5, M5.1–M5.3 y M6.1–M6.6.
- **34 planos sin escena registrada.**
- Los 18 planos conservan preview, QA visual y aprobación científica como pendientes hasta la inspección de los MP4.
- M2.3 y M2.5 ya tienen modelos numéricos, escenas Manim y pruebas de regresión; M5.3 añade el modelo de cuantización y la distinción ℓ¹/ℓ²; M6.5 incorpora OLA/OLS y STFT compleja; M6.6 incorpora la matriz prolata y el compromiso de resolución multitaper. Los previews y QA visual siguen pendientes.
- Este documento es un registro de correcciones para la próxima V4.4, no una sustitución silenciosa de V4.3.
