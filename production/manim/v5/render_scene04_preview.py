from __future__ import annotations

from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter
from matplotlib.gridspec import GridSpec

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from dft_studio.experiments.scene_04_periodogram_welch import (  # noqa: E402
    compute_welch_manual, estimate_conditional_mean, run_scene04_experiment,
)

OUT = Path('media/SC04_preview_S1_640x360_2fps.mp4')
OUT.parent.mkdir(parents=True, exist_ok=True)
FPS = 2
DURATION = 200
TOTAL = FPS * DURATION
BG = '#0B101B'
FG = '#E2E8F0'
THEORY = '#F8FAFC'
RED = '#F43F5E'
CYAN = '#38BDF8'
GREEN = '#10B981'
AMBER = '#F59E0B'

exp = run_scene04_experiment(seed=42)

fig = plt.figure(figsize=(12.8, 7.2), dpi=50, facecolor=BG)
gs = GridSpec(2, 2, figure=fig, left=0.07, right=0.97, bottom=0.09, top=0.87,
              width_ratios=[1.2, 1], height_ratios=[1, 1], hspace=0.36, wspace=0.26)
ax_main = fig.add_subplot(gs[:, 0])
ax_top = fig.add_subplot(gs[0, 1])
ax_bottom = fig.add_subplot(gs[1, 1])
axes = (ax_main, ax_top, ax_bottom)
for ax in axes:
    ax.set_facecolor(BG)
    ax.tick_params(colors=FG, labelsize=8)
    for sp in ax.spines.values():
        sp.set_color('#334155')
    ax.grid(alpha=0.12, color='#94A3B8')


def style(ax, title, xlabel, ylabel):
    ax.set_title(title, color=FG, fontsize=10, loc='left', pad=8)
    ax.set_xlabel(xlabel, color=FG, fontsize=8)
    ax.set_ylabel(ylabel, color=FG, fontsize=8)

style(ax_main, 'E4.1 · PERIOD0GRAMA: VARIANZA PERSISTENTE', 'Frecuencia (Hz)', 'PSD (dB/Hz)')
style(ax_top, 'E4.2 · WELCH: LONGITUD DE SEGMENTO', 'Frecuencia (Hz)', 'PSD (dB/Hz)')
style(ax_bottom, 'E4.3–E4.4 · DITHER Y EVENTOS', 'Muestra', 'Amplitud / nivel')
ax_main.set_xlim(0, 500); ax_main.set_ylim(-100, 35)
ax_top.set_xlim(80, 200); ax_top.set_ylim(-100, 10)
ax_bottom.set_xlim(0, 255); ax_bottom.set_ylim(-1.5, 1.5)

colors = ['#FDA4AF', '#FB7185', RED]
incoming_sc03 = np.random.default_rng(2026).normal(0.0, 1.0, size=256)
incoming_sc03_mag = np.abs(np.fft.rfft(incoming_sc03))
incoming_sc03_freq_hz = np.arange(incoming_sc03_mag.size) * exp.sample_rate_hz / 256
incoming_line, = ax_main.plot(
    incoming_sc03_freq_hz, 20*np.log10(np.maximum(incoming_sc03_mag, 1e-12)),
    color=CYAN, lw=1.5, alpha=0.98, label='SC03 raw |X[k]| · N=256'
)
period_lines = []
for n, color in zip((512, 2048, 8192), colors):
    f = exp.periodogram_frequencies[n]
    p = exp.periodograms[n]
    line, = ax_main.plot(f, 10*np.log10(np.maximum(p, 1e-12)), color=color, lw=0.9, alpha=0.8,
                         label=f'N={n}')
    period_lines.append(line)
f = exp.frequencies_hz
truth, = ax_main.plot(f, 10*np.log10(np.maximum(exp.theoretical_psd, 1e-12)), color=THEORY,
                      lw=1.6, ls='--', label='PSD teórica S1')
ax_main.legend(facecolor=BG, edgecolor='#334155', labelcolor=FG, fontsize=7, loc='upper right')

seg_curves=[]
for length, color in zip((64,256,1024),('#93C5FD',CYAN,'#60A5FA')):
    tt=np.arange(exp.signal.size)/exp.sample_rate_hz
    rng=np.random.default_rng(204)
    x=0.85*np.sin(2*np.pi*120*tt)+0.85*np.sin(2*np.pi*130*tt)+0.18*rng.normal(size=tt.size)
    wf, wp, _=compute_welch_manual(x, exp.sample_rate_hz, length, length//2, 'hann')
    ln,=ax_top.plot(wf,10*np.log10(np.maximum(wp,1e-12)),color=color,lw=1.3,alpha=0.9,label=f'L={length}')
    seg_curves.append(ln)
ax_top.legend(facecolor=BG,edgecolor='#334155',labelcolor=FG,fontsize=7,loc='upper right')

sample_y=exp.binary_signal[:256]
xx=np.arange(256)
wave,=ax_bottom.step(xx,sample_y,where='post',color=GREEN,lw=0.9,label='y[n] = ±1')
marks=ax_bottom.vlines(exp.binary_transition_indices[exp.binary_transition_indices<256],-1.15,1.15,
                       color=AMBER,lw=0.45,alpha=0.45,label='transiciones')
ax_bottom.legend(facecolor=BG,edgecolor='#334155',labelcolor=FG,fontsize=7,loc='upper right')

header=fig.text(0.07,0.94,'DFT-STUDIO  /  ESCENA 04',color=FG,fontsize=13,weight='bold')
status=fig.text(0.97,0.94,'PREVIEW S1 · NO ES MÁSTER MANIM',color=AMBER,fontsize=8,ha='right')
formula=fig.text(0.52,0.02,r'$\operatorname{Var}\{I_N(\omega)\}\not\to 0$   ·   '
                 r'$\mathbb{E}[y\mid x]=x/A$   ·   '
                 r'$\mathbb{E}[y\mid x]\not\Rightarrow P_{yy}=P_{xx}/A^2$',
                 color=FG,fontsize=9,ha='center')

writer=FFMpegWriter(fps=FPS,codec='h264',bitrate=500,
                    metadata={'title':'DFT-STUDIO Scene 04 preview','artist':'DFT Computational Laboratory',
                              'comment':'Review preview generated from S1 data; not a Manim master render.'})

with writer.saving(fig,str(OUT),dpi=50):
    for frame in range(TOTAL):
        t=frame/FPS
        # E4.1 (0-32 s): expose three increasingly long periodograms.
        if t < 32:
            idx=min(2,int(t/10.5))
            incoming_line.set_alpha(0.98)
            for i,line in enumerate(period_lines):
                line.set_alpha(0.95 if i<=idx else 0.08)
                line.set_linewidth(1.3 if i==idx else 0.8)
            ax_main.set_title(f'E4.1 · PERIOD0GRAMA: N = {(512,2048,8192)[idx]}',color=FG,fontsize=10,loc='left')
            for line in seg_curves: line.set_alpha(0.06)
            wave.set_alpha(0.05); marks.set_alpha(0.02)
        # E4.2 (32-74 s): change Welch segment length and show trade-off.
        elif t < 74:
            ix=min(2,int((t-32)/14))
            incoming_line.set_alpha(0.05)
            for line in period_lines: line.set_alpha(0.08)
            for i,line in enumerate(seg_curves): line.set_alpha(0.95 if i==ix else 0.08)
            ax_top.set_title(f'E4.2 · WELCH: L = {(64,256,1024)[ix]}',color=FG,fontsize=10,loc='left')
            wave.set_alpha(0.05); marks.set_alpha(0.02)
        # E4.3 (74-116 s): display binary stream and transition events.
        elif t < 116:
            incoming_line.set_alpha(0.05)
            for line in period_lines: line.set_alpha(0.05)
            for line in seg_curves: line.set_alpha(0.05)
            wave.set_alpha(1.0); marks.set_alpha(0.9)
            ax_bottom.set_title('E4.3 · COMPARADOR DE 1 BIT Y DITHER UNIFORME',color=FG,fontsize=10,loc='left')
        # E4.4 (116-160 s): lag-zero correction warning.
        elif t < 160:
            incoming_line.set_alpha(0.05)
            for line in period_lines: line.set_alpha(0.05)
            for line in seg_curves: line.set_alpha(0.05)
            wave.set_alpha(1.0); marks.set_alpha(1.0)
            ax_bottom.set_title('E4.4 · EVENTOS DISCRETOS Y CORRECCIÓN DEL LAG CERO',color=AMBER,fontsize=10,loc='left')
        # E4.5 (160-200 s): compare all PSD methods and handoff.
        else:
            incoming_line.set_alpha(0.05)
            for i,line in enumerate(period_lines): line.set_alpha(0.85 if i==2 else 0.1)
            for line in seg_curves: line.set_alpha(0.95)
            wave.set_alpha(0.25); marks.set_alpha(0.2)
            if t >= 192:
                ax_top.set_title('SC05 · VENTANA CORTA: M = 115 · fs = 500 kHz',color=AMBER,fontsize=10,loc='left')
            else:
                ax_top.set_title('E4.5 · COMPARACIÓN ESPECTRAL',color=FG,fontsize=10,loc='left')
        writer.grab_frame()

plt.close(fig)
print(OUT)