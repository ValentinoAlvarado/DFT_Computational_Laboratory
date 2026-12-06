from __future__ import annotations

import argparse
import json
import math
import subprocess
import time
import wave
from pathlib import Path
import sys

import cv2
import matplotlib as mpl
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.mathtext import MathTextParser

BASE = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
ENGINE = BASE / 'DFT_STUDIO_REBOOT_V3' / 'production'
sys.path.insert(0, str(ENGINE))
from dft_studio.cinema.audio_signature import FrequencySignature, HarmonicPartial
from dft_studio.mathematics.fourier import ConjugateFourierPair, FiniteFourierSeries
from render_field_cinema_v3 import make_side_panel, compose_panel, W, H, FPS, PANEL_W, WHITE

OUT = BASE / 'outputs'
QA = BASE / 'qa'
AUDIO = BASE / 'audio'
for p in (OUT, QA, AUDIO):
    p.mkdir(parents=True, exist_ok=True)

DURATION = 30.0
N_FRAMES = int(DURATION * FPS)
FIELD_W = W - PANEL_W - 12
SS = 2
BLACK = (0, 0, 0)
WHITE_RGBA = (244, 247, 250, 255)
CYAN = (60, 214, 241, 255)
AMBER = (255, 179, 75, 255)
MUTED = (122, 150, 171, 220)
GREEN = (130, 231, 187, 255)

mpl.rcParams['mathtext.fontset'] = 'stix'
MATH = MathTextParser('agg')
FONT_TEXT_PATH = findfont(FontProperties(family='STIXGeneral'))
FONT_LABEL = ImageFont.truetype(FONT_TEXT_PATH, 24 * SS)
FONT_SMALL = ImageFont.truetype(FONT_TEXT_PATH, 19 * SS)
FONT_TINY = ImageFont.truetype(FONT_TEXT_PATH, 16 * SS)


def smooth(v: float) -> float:
    x = float(np.clip(v, 0.0, 1.0))
    return x * x * (3.0 - 2.0 * x)


def smoother(v: float) -> float:
    x = float(np.clip(v, 0.0, 1.0))
    return x*x*x*(x*(x*6.0-15.0)+10.0)


def draw_arrow(draw: ImageDraw.ImageDraw, start, end, color, width=3, head=13):
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    length = math.hypot(dx, dy)
    if length < 3:
        return
    ux, uy = dx / length, dy / length
    head = min(head, max(5 * SS, length * 0.30))
    bx, by = ex - head * ux, ey - head * uy
    px, py = -uy * head * 0.48, ux * head * 0.48
    glow = tuple(color[:3]) + (50,)
    draw.line((sx, sy, ex, ey), fill=glow, width=width * 5)
    draw.line((sx, sy, ex, ey), fill=color, width=width)
    draw.polygon([(ex, ey), (bx + px, by + py), (bx - px, by - py)], fill=color)


def draw_dashed(draw: ImageDraw.ImageDraw, a, b, color, width=2, dash=11, gap=8):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    if length <= 1e-6:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        end = min(pos + dash, length)
        draw.line((ax + ux*pos, ay + uy*pos, ax + ux*end, ay + uy*end), fill=color, width=width)
        pos += dash + gap


def draw_axis(draw, width_px, height_px, origin, alpha=1.0):
    ox, oy = origin
    axis = (int(180*alpha), int(197*alpha), int(211*alpha), 255)
    label = (int(238*alpha), int(244*alpha), int(249*alpha), 255)
    sublabel = (int(122*alpha), int(150*alpha), int(171*alpha), 255)
    draw.line((70*SS, oy, (width_px-70*SS), oy), fill=axis, width=2*SS)
    draw.line((ox, 90*SS, ox, 710*SS), fill=axis, width=2*SS)
    for k in (-1, 1):
        x = ox + k * 1.0 * SCALE
        draw.line((x, oy-7*SS, x, oy+7*SS), fill=axis, width=2*SS)
        y = oy - k * 1.0 * SCALE
        draw.line((ox-7*SS, y, ox+7*SS, y), fill=axis, width=2*SS)
    draw.text((width_px-185*SS, oy+17*SS), 'Re(z)', font=FONT_LABEL, fill=label)
    draw.text((ox+16*SS, 82*SS), 'Im(z)', font=FONT_LABEL, fill=label)
    draw.text((ox+13*SS, oy+12*SS), '0', font=FONT_SMALL, fill=sublabel)
    draw.text((ox+SCALE-10*SS, oy+15*SS), '1', font=FONT_TINY, fill=sublabel)
    draw.text((ox-SCALE-17*SS, oy+15*SS), '−1', font=FONT_TINY, fill=sublabel)
    draw.text((ox+14*SS, oy-SCALE-12*SS), 'i', font=FONT_TINY, fill=sublabel)
    draw.text((ox+14*SS, oy+SCALE-22*SS), '−i', font=FONT_TINY, fill=sublabel)


def add_math_label(base: Image.Image, expression: str, position, size=25, color=WHITE, alpha=255):
    parsed = MATH.parse(f'${expression}$', dpi=190, prop=FontProperties(size=size))
    mask = np.asarray(parsed.image, dtype=np.uint8)
    rgba = np.zeros((mask.shape[0], mask.shape[1], 4), dtype=np.uint8)
    rgba[:, :, :3] = np.asarray(color, dtype=np.uint8)
    rgba[:, :, 3] = np.clip(mask.astype(np.float32) * (alpha/255.0), 0, 255).astype(np.uint8)
    tile = Image.fromarray(rgba, 'RGBA')
    base.alpha_composite(tile, (int(position[0]), int(position[1])))


def square_partial(theta: np.ndarray, max_odd: int) -> np.ndarray:
    """Evaluate the odd-harmonic model through the shared Fourier domain layer."""
    series = FiniteFourierSeries.square_wave_partial(max_odd)
    return series.evaluate_real(theta)


def make_score(path: Path):
    sr = 48000
    n = int(sr * DURATION)
    t = np.arange(n, dtype=np.float64) / sr
    fade = np.minimum(1.0, t/1.4) * np.minimum(1.0, (DURATION-t)/1.8)
    # Persistent low-frequency signature shared with shot 1.1.
    signature = FrequencySignature(
        fundamental_hz=41.0,
        modulation_depth_hz=3.2,
        modulation_rate_hz=1.0 / 18.0,
        partials=(
            HarmonicPartial(1, 1.0, 0.0),
            HarmonicPartial(2, 0.375, 0.45),
            HarmonicPartial(3, 1.0 / 6.0, 0.90),
        ),
        stereo_phase_offset=0.035,
        output_gain=0.024,
    )
    base_stereo = signature.render(0.0, DURATION, sr).astype(np.float64)
    left, right = base_stereo[:, 0].copy(), base_stereo[:, 1].copy()
    for idx, t0 in enumerate((7.0, 11.0, 15.0, 19.0)):
        env = np.clip((t-t0)/0.8, 0, 1) * np.clip((t0+1.2-t)/0.8, 0, 1)
        freq = (82.0, 123.0, 205.0, 287.0)[idx]
        tone = 0.0055*env*np.sin(2*np.pi*freq*(t-t0))
        left += tone
        right += tone*np.cos(0.11*idx)
    u = t - 18.0
    env = np.exp(-((u-1.0)/1.6)**2)
    sweep_phase = 2*np.pi*(35*u + 10*u*u)
    whoosh = 0.009*env*(np.sin(sweep_phase)+0.28*np.sin(2.0*sweep_phase+0.2))
    left += whoosh * np.clip(1.0-(u/4.0), 0, 1)
    right += whoosh * np.clip(u/4.0, 0, 1)
    stereo = np.column_stack((left, right))*fade[:, None]
    peak = np.max(np.abs(stereo))
    stereo = stereo/max(peak, 1e-9)*0.58
    pcm = (np.clip(stereo, -1, 1)*32767).astype('<i2')
    with wave.open(str(path), 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())


# Main field coordinate system, in 2x supersampled local viewport coordinates.
SCALE = 304 * SS
ORIGIN = (624 * SS, 386 * SS)


def build_field_frame(t: float) -> np.ndarray:
    canvas = Image.new('RGBA', (FIELD_W*SS, H*SS), (0, 0, 0, 255))
    draw = ImageDraw.Draw(canvas, 'RGBA')
    ox, oy = ORIGIN
    plane_alpha = smooth(min(1.0, t/1.1)) * (1.0 - smooth((t-17.2)/3.4))
    draw_axis(draw, FIELD_W*SS, H*SS, ORIGIN, plane_alpha)

    title_intro = smooth(t / 0.18) * (1.0 - smooth((t - 0.34) / 0.22))
    title_return = smooth((t - 10.95) / 0.45) * (1.0 - smooth((t - 16.55) / 0.55))
    title_alpha = int(220 * max(title_intro, 0.82 * title_return))
    if title_alpha > 0:
        draw.text((74*SS, 46*SS), 'ROTACIONES CONJUGADAS EN  ℂ', font=FONT_SMALL,
                  fill=(170, 194, 211, title_alpha))

    if 0.6 <= t <= 10.8:
        draw.rectangle((210*SS, 88*SS, 1010*SS, 205*SS), fill=(0, 0, 0, 255))
    if 0.6 <= t <= 5.0:
        a = smooth((t-0.6)/0.7) * (1.0-smooth((t-4.2)/0.8))
        y = int((114.0 - 62.0*smooth((t-3.8)/0.8))*SS)
        add_math_label(canvas, r'a_ncos(nomega_0t)+b_nsin(nomega_0t)',
                       (245*SS, y), 31, (235, 241, 246), int(235*a))
    if 4.9 <= t <= 10.8:
        a = smooth((t-4.9)/0.8) * (1.0-smooth((t-9.9)/0.9))
        add_math_label(canvas, r'c_ne^{inomega_0t}+c_{-n}e^{-inomega_0t}',
                       (245*SS, 114*SS), 31, (235, 241, 246), int(235*a))

    plane_fade = 1.0 - smooth(max(0.0, (t-18.0)/3.0))
    if plane_fade > 0.015:
        theta = 2*np.pi*(t-4.0)/7.0
        if t < 10.5:
            harmonics = [1]
        elif t < 18.0:
            harmonics = [1]
            for n in (3, 5, 7, 9):
                reveal = smooth((t-(10.5 + (n-3)*0.72))/0.65)
                if reveal > 0.01:
                    harmonics.append(n)
        else:
            harmonics = []

        if harmonics:
            running = 0.0
            pair_components = []
            for n in harmonics:
                pair_model = ConjugateFourierPair.from_real_coefficients(
                    harmonic=n,
                    omega0_rad_s=1.0,
                    cosine_coefficient=0.0,
                    sine_coefficient=4.0 / (math.pi * n),
                )
                phasors = pair_model.evaluate(theta)
                positive = complex(phasors.positive.item())
                negative = complex(phasors.negative.item())
                plus_tip = (
                    ox + positive.real * SCALE,
                    oy - positive.imag * SCALE,
                )
                minus_tip = (
                    ox + negative.real * SCALE,
                    oy - negative.imag * SCALE,
                )
                contribution = float(phasors.resultant.real)
                pair_components.append((n, plus_tip, minus_tip, contribution))
                running += contribution
            for n, plus_tip, minus_tip, contribution in pair_components:
                age = smooth(min(1.0, (t-(10.5 + max(0,n-3)*0.72))/0.65)) if n > 1 else 1.0
                alpha = int((226 if n == 1 else 185) * plane_fade * max(0.45, age))
                cyan = (CYAN[0], CYAN[1], CYAN[2], alpha)
                amber = (AMBER[0], AMBER[1], AMBER[2], alpha)
                draw_arrow(draw, ORIGIN, plus_tip, cyan, width=2*SS, head=10*SS)
                draw_arrow(draw, ORIGIN, minus_tip, amber, width=2*SS, head=10*SS)
                draw_dashed(draw, plus_tip, (plus_tip[0], oy), (CYAN[0], CYAN[1], CYAN[2], int(alpha*0.56)), width=1*SS, dash=8*SS, gap=6*SS)
                draw_dashed(draw, minus_tip, (minus_tip[0], oy), (AMBER[0], AMBER[1], AMBER[2], int(alpha*0.56)), width=1*SS, dash=8*SS, gap=6*SS)
                if n == 1 and t < 12.5:
                    draw.text((int(plus_tip[0]+7*SS), int(plus_tip[1]-30*SS)), '+1', font=FONT_TINY, fill=cyan)
                    draw.text((int(minus_tip[0]+7*SS), int(minus_tip[1]+9*SS)), '−1', font=FONT_TINY, fill=amber)
            cumulative = 0.0
            for n, _, _, contribution in pair_components:
                x0 = ox + cumulative*SCALE
                x1 = ox + (cumulative+contribution)*SCALE
                draw_arrow(draw, (x0, oy), (x1, oy), (235, 242, 248, int(100*plane_fade)), width=2*SS, head=8*SS)
                cumulative += contribution
            draw_arrow(draw, ORIGIN, (ox + running*SCALE, oy), (250, 252, 255, int(248*plane_fade)), width=3*SS, head=14*SS)
            add_math_label(canvas, r'operatorname{Im}(p_{+n}+p_{-n})=0', (770*SS, 675*SS), 18,
                           (174, 195, 211), int(220*plane_fade))
            add_math_label(canvas, r'2operatorname{Re}(c_ne^{inomega_0t})', (770*SS, 710*SS), 18,
                           (174, 195, 211), int(205*plane_fade))

    wave_alpha = smooth((t-16.8)/2.6)
    if wave_alpha > 0.01:
        expansion = smooth((t-20.0)/6.0)
        wave_mid = (899.0 - 300.0*expansion)*SS
        wave_top = wave_mid - (185.0 + 65.0*expansion)*SS
        wave_left = 86*SS
        wave_right = (FIELD_W-70)*SS
        col = (170, 189, 207, int(185*wave_alpha))
        draw.line((wave_left, wave_mid, wave_right, wave_mid), fill=col, width=2*SS)
        draw.line((ox, wave_top, ox, 1010*SS), fill=(115, 140, 160, int(100*wave_alpha)), width=1*SS)
        draw.text((wave_right-90*SS, wave_mid+18*SS), 'ω₀t', font=FONT_SMALL, fill=col)
        draw.text((wave_left, wave_top-22*SS), 'SEÑAL REAL RECONSTRUIDA', font=FONT_SMALL,
                  fill=(int(170*wave_alpha), int(194*wave_alpha), int(211*wave_alpha), 255))
        draw.text((wave_left, wave_mid-150*SS), 'f(t)', font=FONT_SMALL,
                  fill=(int(170*wave_alpha), int(194*wave_alpha), int(211*wave_alpha), 255))
        if t < 18.8:
            max_odd = 1
        elif t < 20.0:
            max_odd = 3
        elif t < 21.0:
            max_odd = 5
        elif t < 22.1:
            max_odd = 9
        else:
            max_odd = 17
        zoom = 1.0 + 1.85*smooth((t-26.0)/3.0)
        theta_grid = np.linspace(-math.pi/zoom, math.pi/zoom, 1500)
        signal = square_partial(theta_grid, max_odd)
        xcoords = wave_left + (theta_grid-theta_grid[0])/(theta_grid[-1]-theta_grid[0])*(wave_right-wave_left)
        amp_scale = (125.0 + 105.0*expansion)*SS
        ycoords = wave_mid - signal*amp_scale
        pts = [(int(x), int(y)) for x,y in zip(xcoords, ycoords, strict=True)]
        draw.line(pts, fill=(245, 248, 252, int(245*wave_alpha)), width=3*SS, joint='curve')
        draw.text((wave_right-190*SS, wave_top-20*SS), f'N = {max_odd}', font=FONT_SMALL,
                  fill=(145, 177, 199, int(225*wave_alpha)))
        if t >= 27.0:
            add_math_label(canvas, r'	heta=0', (ox+16*SS, wave_top+2*SS), 17,
                           (210, 221, 232), int(230*wave_alpha))

    main = canvas.convert('RGB').resize((FIELD_W, H), Image.Resampling.LANCZOS)
    frame = np.zeros((H, W, 3), dtype=np.uint8)
    frame[:, PANEL_W+12:] = np.asarray(main, dtype=np.uint8)
    return frame


def render(start_frame: int, end_frame: int, chunk_output: Path):
    if not (0 <= start_frame < end_frame <= N_FRAMES):
        raise ValueError(f'Invalid frame interval: {start_frame}:{end_frame}')
    score = AUDIO/'DFT_STUDIO_ACT_I_SHOT_1_2_SCORE.wav'
    if not score.exists():
        make_score(score)
    panels = [
        make_side_panel('SERIE REAL / FORMA TRIGONOMÉTRICA', [
            (r'f_n(t)=a_ncos(nomega_0t)', 20),
            (r'+b_nsin(nomega_0t)', 20),
            (r'f(t)=rac{a_0}{2}+sum_{n=1}^{infty}f_n(t)', 19),
        ], notes=['Cada armónico real se estudia por separado.']),
        make_side_panel('COEFICIENTES EN EL PLANO COMPLEJO', [
            (r'c_n=rac{a_n-i b_n}{2}', 24),
            (r'c_{-n}=overline{c_n}', 24),
        ], notes=['Para f(t) real: simetría hermítica.', 'Frecuencia +n: cian  /  −n: ámbar']),
        make_side_panel('SUMA DE FASORES CONJUGADOS', [
            (r'f_n(t)=c_ne^{inomega_0t}+c_{-n}e^{-inomega_0t}', 18),
            (r'=2operatorname{Re}(c_ne^{inomega_0t})', 21),
        ], notes=['Las partes imaginarias se cancelan exactamente.', 'La suma pertenece al eje real.']),
        make_side_panel('RECONSTRUCCIÓN DE UNA SEÑAL REAL', [
            (r'S_N(	heta)=rac{4}{pi}sum_{m=0}^{M}rac{sin((2m+1)	heta)}{2m+1}', 17),
            (r'c_n=-rac{2i}{pi n},quad n;mathrm{impar}', 18),
        ], notes=['Modelo ilustrativo: onda cuadrada normalizada.', 'La convergencia en el salto se aborda en el plano 1.3.']),
    ]
    panel_times = (0.0, 4.0, 10.5, 18.0)
    ff = [
        'ffmpeg','-hide_banner','-loglevel','error','-y',
        '-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0',
        '-an','-c:v','libx264','-preset','medium','-crf','17','-profile:v','high',
        '-pix_fmt','yuv420p','-g','48','-sc_threshold','0','-movflags','+faststart',str(chunk_output)
    ]
    chunk_output.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(ff, stdin=subprocess.PIPE)
    if proc.stdin is None:
        raise RuntimeError('FFmpeg pipe unavailable')
    sample_frames = []
    started = time.time()
    try:
        for fi in range(start_frame, end_frame):
            t = fi/FPS
            active = max(i for i,pt in enumerate(panel_times) if t >= pt)
            fade = smooth((t-panel_times[active+1]+0.65)/1.3) if active < len(panels)-1 else 0.0
            panel = Image.blend(panels[active], panels[active+1], fade) if active < len(panels)-1 else panels[active]
            frame = build_field_frame(t)
            frame = compose_panel(frame, panel, f't = {t:05.2f} s   |   plano complejo  ℂ   |   armónicos impares')
            proc.stdin.write(frame.tobytes())
            if fi in {start_frame, (start_frame+end_frame)//2, end_frame-1}:
                sample_frames.append((fi, frame.copy()))
        proc.stdin.close()
        code = proc.wait()
        if code:
            raise RuntimeError(f'FFmpeg exited with {code}')
    finally:
        if proc.poll() is None:
            proc.kill()
    for idx, fr in sample_frames:
        cv2.imwrite(str(QA/f'SHOT_1_2_FRAME_{idx:04d}.jpg'), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    elapsed = time.time()-started
    print(json.dumps({'chunk':str(chunk_output),'start_frame':start_frame,'end_frame':end_frame,'frames':end_frame-start_frame,'elapsed_seconds':round(elapsed,2)},indent=2))


def concat_chunks(chunk_list: Path, output: Path, score: Path):
    cmd = [
        'ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(chunk_list),
        '-i',str(score),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k',
        '-ar','48000','-ac','2','-shortest','-movflags','+faststart',str(output)
    ]
    subprocess.run(cmd, check=True)
    probe = subprocess.run([
        'ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,sample_rate,channels',
        '-of','json',str(output)
    ], check=True, capture_output=True, text=True)
    meta = json.loads(probe.stdout)
    (QA/'SHOT_1_2_FINAL_PROBE.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    subprocess.run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'], check=True)
    (QA/'SHOT_1_2_FULL_DECODE.log').write_text('', encoding='utf-8')
    print(json.dumps({'output':str(output),'probe':meta,'full_decode':'PASS'},indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start-frame', type=int, default=0)
    parser.add_argument('--end-frame', type=int, default=N_FRAMES)
    parser.add_argument('--chunk-output', type=Path, default=OUT/'shot_1_2_chunk.mp4')
    parser.add_argument('--concat-list', type=Path, default=None)
    parser.add_argument('--output', type=Path, default=OUT/'DFT_STUDIO_ACT_I_SHOT_1_2_COMPLEX_FOURIER_1080p24.mp4')
    args = parser.parse_args()
    if args.concat_list:
        score = AUDIO/'DFT_STUDIO_ACT_I_SHOT_1_2_SCORE.wav'
        if not score.exists():
            make_score(score)
        concat_chunks(args.concat_list, args.output, score)
    else:
        render(args.start_frame, args.end_frame, args.chunk_output)


if __name__ == '__main__':
    main()
