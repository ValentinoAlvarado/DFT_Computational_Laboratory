# Informe de control matemático — Fourier Epicycles Film Pilot

## Convenciones
- \(T=1\) normalizado y \(\omega_0=2\pi/T=2\pi\ \mathrm{rad/s}\).
- \(c_k=|c_k|e^{j\phi_k}\), \(v_k(t)=c_ke^{jk\omega_0t}\).
- \(z_K(t)=\sum_{|k|\le K}v_k(t)\).

## Dos casos distintos
**Señal real:** los coeficientes se construyen en pares conjugados, con \(c_0\in\mathbb R\):
\[
c_{-k}=\overline{c_k}.
\]
El modelo comprueba \(\max_k|c_{-k}-\overline{c_k}|\) y la parte imaginaria de la señal evaluada.

**Contorno complejo:** el espectro se define deliberadamente sin simetría Hermitiana. No se presenta como una señal real.

## Sentido de giro
\[
\frac{d}{dt}\arg v_k(t)=k\omega_0.
\]
Con el convenio \(e^{+jk\omega_0t}\), \(k>0\) gira antihorario y \(k<0\) horario.

## Parseval y truncamiento
\[
\operatorname{RMSE}(K)=
\sqrt{\frac1N\sum_n|z(t_n)-z_K(t_n)|^2}
=
\sqrt{\sum_{|k|>K}|c_k|^2}.
\]
La escena contrasta RMSE muestreado y Parseval para \(K\in\{0,1,2,3,5,6,8\}\).

| K | RMSE de Parseval |
|---:|---:|
| 0 | 0.9346790893 |
| 1 | 0.5539178639 |
| 2 | 0.3985285435 |
| 3 | 0.2010596926 |
| 5 | 0.1068877916 |
| 6 | 0.0540832691 |
| 8 | 0.0000000000 |

## Alcance
Los coeficientes son sintéticos, no mediciones. Parseval se comprueba para el modelo finito especificado; no detecta energía fuera del espectro seleccionado. \(\operatorname{RMSE}(8)=0\) solo afirma que este ejemplo no tiene más armónicos no nulos.


## Activación continua durante la animación

Para evitar una aparición abrupta de los armónicos, la animación interpola su activación mediante

\[
\alpha_k(\kappa)=\operatorname{clip}(1+\kappa-|k|,0,1),
\qquad
z_{\kappa}(t)=\sum_k\alpha_k(\kappa)c_ke^{jk\omega_0t}.
\]

El error correspondiente es

\[
\operatorname{RMSE}_{\alpha}(\kappa)
=\left(\sum_k|1-\alpha_k(\kappa)|^2|c_k|^2\right)^{1/2}.
\]

Para valores enteros \(\kappa=K\), esta expresión coincide con el RMSE del truncamiento duro \(|k|\le K\). Para valores fraccionarios representa la transición ponderada y no debe etiquetarse como un truncamiento entero. La curva representada debe ser densa y calcularse con la misma función usada por el marcador móvil.
