from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import fitz

EXPECTED_SHA256 = "3c2b9e041f731d75b263da60e393e6f7f85ed6134dc1b0e3093093097c1b490d"
OFFICIAL_WORDS = 6384
OFFICIAL_NARRATION_SECONDS = 2736.0
DEMONSTRATIONS_SECONDS = 240.0
TRANSITIONS_SECONDS = 120.0
TOTAL_TARGET_SECONDS = 3096.0
SHOT_PATTERN = re.compile(r"(?m)^\s*(M\d+\.\d+)\s*[—-]\s*(.+?)\s*$")
WORD_PATTERN = re.compile(r"\b[\wÁÉÍÓÚÜÑáéíóúüñ]+(?:[’'/-][\wÁÉÍÓÚÜÑáéíóúüñ]+)*\b")


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def get_field(block: str, label: str, next_label: str | None = None) -> str:
    start = block.find(label)
    if start < 0:
        return ""
    start += len(label)
    if next_label:
        end = block.find(next_label, start)
        if end >= 0:
            return clean(block[start:end])
    return clean(block[start:])


def extract_shots(pdf_path: Path) -> list[dict[str, Any]]:
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"Source PDF checksum mismatch. Expected {EXPECTED_SHA256}; got {digest}.")

    pdf = fitz.open(pdf_path)
    if len(pdf) != 24:
        raise ValueError(f"Expected 24 pages; found {len(pdf)}.")
    pages = [page.get_text(sort=True) for page in pdf]
    page_ranges = []
    page_offset = 0
    for page_text in pages:
        page_ranges.append((page_offset, page_offset + len(page_text)))
        page_offset += len(page_text) + 1
    full_text = "\n".join(pages)
    headings = list(SHOT_PATTERN.finditer(full_text))
    if len(headings) != 52:
        raise ValueError(f"Expected 52 shot headings; found {len(headings)}.")

    shots = []
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(full_text)
        block = full_text[match.start() : end]
        locution_field = get_field(block, "Locución:")
        opening = locution_field.find("«")
        closing = locution_field.find("»", opening + 1) if opening >= 0 else -1
        if opening < 0 or closing < 0:
            raise ValueError(f"Could not extract exact quoted narration for {match.group(1)}.")
        narration = clean(locution_field[opening + 1 : closing])
        if not narration:
            raise ValueError(f"Empty narration for {match.group(1)}.")
        page_number = next(
            (
                i + 1
                for i, (page_start, page_end) in enumerate(page_ranges)
                if page_start <= match.start() < page_end
            ),
            None,
        )
        shots.append(
            {
                "shot_id": match.group(1),
                "title": clean(match.group(2)),
                "source_page": page_number,
                "traceability": get_field(
                    block, "Trazabilidad y Categorías:", "Visualización y Cámara:"
                ),
                "visual_direction": get_field(
                    block, "Visualización y Cámara:", "Ecuaciones y Datos Verificados:"
                ),
                "equations_and_verified_data": get_field(
                    block, "Ecuaciones y Datos Verificados:", "Locución:"
                ),
                "narration": narration,
                "word_count_whitespace": len(narration.split()),
                "word_count_lexical": len(WORD_PATTERN.findall(narration)),
            }
        )
    return shots


def srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    hours, rest = divmod(ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def wrap_words(words: list[str], width: int = 42) -> str:
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    if len(lines) > 2:
        middle = (len(words) + 1) // 2
        return " ".join(words[:middle]) + "\n" + " ".join(words[middle:])
    return "\n".join(lines)


def write_assets(shots: list[dict[str, Any]], output: Path, speech_rate: float) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    total_space_words = sum(s["word_count_whitespace"] for s in shots)
    total_lexical_words = sum(s["word_count_lexical"] for s in shots)
    seconds_per_word = 60.0 / speech_rate
    cursor = 0.0
    manifest_shots = []
    subtitle_cues = []
    cue_no = 1

    for shot in shots:
        duration = shot["word_count_whitespace"] * seconds_per_word
        start = cursor
        end = start + duration
        manifest_shots.append(
            {
                **shot,
                "voiceover_file": f"voiceover_per_shot/{shot['shot_id'].replace('.', '_')}.wav",
                "estimated_speech_seconds": round(duration, 3),
                "estimated_start_seconds": round(start, 3),
                "estimated_end_seconds": round(end, 3),
                "audio_status": "NOT_RECORDED",
            }
        )
        tokens = shot["narration"].split()
        for offset in range(0, len(tokens), 12):
            chunk = tokens[offset : offset + 12]
            cue_duration = max(1.0, len(chunk) * seconds_per_word)
            subtitle_cues.append(
                f"{cue_no}\n{srt_time(cursor)} --> {srt_time(cursor + cue_duration)}\n"
                f"{wrap_words(chunk)}\n"
            )
            cursor += cue_duration
            cue_no += 1
        # Correct the running clock to the exact word-based shot boundary.
        cursor = end

    markdown = [
        "# DFT-STUDIO V4.4 — Locución maestra por plano",
        "",
        (
            "Fuente: PDF maestro V4.4 de 24 páginas. La locución se copia literalmente "
            "del texto delimitado por « » en cada plano."
        ),
        "",
        f"- Planos: {len(shots)}",
        f"- Conteo declarado por el PDF: {OFFICIAL_WORDS:,} palabras",
        f"- Conteo extraído por separación de espacios: {total_space_words:,}",
        f"- Conteo extraído por tokenización léxica: {total_lexical_words:,}",
        (
            "- Diferencia del conteo por espacios frente al total declarado: "
            f"{total_space_words - OFFICIAL_WORDS:+,}"
        ),
        f"- Locución estimada a {speech_rate:g} ppm: {cursor:.3f} s ({srt_time(cursor)})",
        f"- Presupuesto oficial de locución: {OFFICIAL_NARRATION_SECONDS:.0f} s (45:36)",
        "- La SRT es una estimación lineal; debe regenerarse/alinearse con el audio real.",
        (
            "- Los 240 s de demostraciones y 120 s de transiciones son presupuestos "
            "agregados del PDF; no se asignan arbitrariamente a planos."
        ),
        "",
    ]
    for shot in manifest_shots:
        markdown.extend(
            [
                f"## {shot['shot_id']} — {shot['title']}",
                "",
                f"**Página fuente:** {shot['source_page']}  ",
                f"**Palabras por espacios:** {shot['word_count_whitespace']}  ",
                f"**Duración estimada:** {shot['estimated_speech_seconds']:.2f} s",
                "",
                "### Trazabilidad y categorías",
                shot["traceability"],
                "",
                "### Visualización y cámara",
                shot["visual_direction"],
                "",
                "### Ecuaciones y datos verificados",
                shot["equations_and_verified_data"],
                "",
                "### Locución exacta del PDF",
                shot["narration"],
                "",
            ]
        )

    (output / "v4_4_narration_master.md").write_text("\n".join(markdown), encoding="utf-8")
    (output / "v4_4_narration_estimated.srt").write_text(
        "\n".join(subtitle_cues), encoding="utf-8-sig"
    )

    timeline = {
        "schema_version": "1.0.0-draft",
        "source_pdf": "docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf",
        "source_sha256": EXPECTED_SHA256,
        "source_pages": 24,
        "shot_count": len(shots),
        "speech_rate_wpm_estimate": speech_rate,
        "official_declared_words": OFFICIAL_WORDS,
        "extracted_words_whitespace": total_space_words,
        "extracted_words_lexical": total_lexical_words,
        "word_count_discrepancy_whitespace": total_space_words - OFFICIAL_WORDS,
        "official_narration_budget_seconds": OFFICIAL_NARRATION_SECONDS,
        "estimated_narration_seconds_from_extracted_text": round(cursor, 3),
        "official_demonstration_budget_seconds": DEMONSTRATIONS_SECONDS,
        "demonstration_allocation_status": "UNALLOCATED_BY_SOURCE_PDF",
        "official_transition_budget_seconds": TRANSITIONS_SECONDS,
        "transition_allocation_status": "UNALLOCATED_BY_SOURCE_PDF",
        "official_total_target_seconds": TOTAL_TARGET_SECONDS,
        "estimated_total_if_extracted_speech_and_global_budgets": round(
            cursor + DEMONSTRATIONS_SECONDS + TRANSITIONS_SECONDS, 3
        ),
        "actual_audio_duration_seconds": None,
        "final_video_duration_seconds": None,
        "shots": manifest_shots,
    }
    (output / "v4_4_narration_manifest.json").write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    with (output / "v4_4_narration_wordcount.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "shot_id",
                "title",
                "source_page",
                "words_whitespace",
                "words_lexical",
                "estimated_speech_seconds_at_rate",
            ]
        )
        for shot in manifest_shots:
            writer.writerow(
                [
                    shot["shot_id"],
                    shot["title"],
                    shot["source_page"],
                    shot["word_count_whitespace"],
                    shot["word_count_lexical"],
                    shot["estimated_speech_seconds"],
                ]
            )

    return {
        "shots": len(shots),
        "official_words": OFFICIAL_WORDS,
        "extracted_words_whitespace": total_space_words,
        "extracted_words_lexical": total_lexical_words,
        "narration_seconds_estimated": round(cursor, 3),
        "estimated_total_with_global_budgets": round(
            cursor + DEMONSTRATIONS_SECONDS + TRANSITIONS_SECONDS, 3
        ),
    }


async def synthesize(shots: list[dict[str, Any]], output: Path, voice: str, rate: str) -> None:
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError("Install requirements/production-audio.txt before using --tts.") from exc

    audio_dir = output / "voiceover_per_shot"
    audio_dir.mkdir(parents=True, exist_ok=True)
    for index, shot in enumerate(shots, start=1):
        target = audio_dir / f"{shot['shot_id'].replace('.', '_')}.mp3"
        print(f"[{index}/52] {shot['shot_id']} — {voice}")
        await edge_tts.Communicate(shot["narration"], voice=voice, rate=rate).save(str(target))

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError(
            "ffmpeg and ffprobe are required to measure and concatenate voiceover clips."
        )

    manifest_path = output / "v4_4_narration_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    cursor = 0.0
    actual_rows = []
    actual_subtitles = []
    cue_number = 1
    for shot, item in zip(shots, manifest["shots"], strict=True):
        audio_path = audio_dir / f"{shot['shot_id'].replace('.', '_')}.mp3"
        probe = subprocess.run(
            [
                ffprobe, "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
            ],
            capture_output=True, text=True, check=True,
        )
        duration = float(probe.stdout.strip())
        if duration <= 0:
            raise RuntimeError(f"Invalid audio duration for {shot['shot_id']}: {duration}")
        item["audio_status"] = "SYNTHESIZED_AND_MEASURED"
        item["actual_audio_duration_seconds"] = round(duration, 3)
        item["actual_audio_start_seconds"] = round(cursor, 3)
        item["actual_audio_end_seconds"] = round(cursor + duration, 3)
        actual_rows.append((shot["shot_id"], audio_path.name, duration))
        tokens = shot["narration"].split()
        total_words = max(1, len(tokens))
        local_cursor = cursor
        for offset in range(0, len(tokens), 12):
            chunk = tokens[offset:offset + 12]
            cue_duration = duration * len(chunk) / total_words
            actual_subtitles.append(
                f"{cue_number}\n{srt_time(local_cursor)} --> "
                f"{srt_time(local_cursor + cue_duration)}\n"
                f"{wrap_words(chunk)}\n"
            )
            local_cursor += cue_duration
            cue_number += 1
        cursor += duration

    manifest["audio_status"] = "ALL_52_SYNTHESIZED_AND_MEASURED"
    manifest["tts_voice"] = voice
    manifest["tts_rate"] = rate
    manifest["actual_voiceover_duration_seconds"] = round(cursor, 3)
    manifest["actual_voiceover_duration_timecode"] = srt_time(cursor)
    manifest["actual_audio_timing_basis"] = (
        "ffprobe duration measured per shot; subtitle cues proportionally "
        "distributed by word count, not forced-aligned"
    )
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output / "v4_4_narration_actual_estimated.srt").write_text(
        "\\n".join(actual_subtitles), encoding="utf-8-sig"
    )
    with (output / "v4_4_voiceover_durations.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["shot_id", "audio_file", "actual_duration_seconds"])
        writer.writerows(actual_rows)

    concat_list = output / "voiceover_concat.txt"
    concat_list.write_text(
        "\\n".join(
            f"file '{(audio_dir / (shot['shot_id'].replace('.', '_') + '.mp3')).as_posix()}'"
            for shot in shots
        ) + "\\n",
        encoding="utf-8",
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-c:a", "libmp3lame", "-q:a", "2",
            str(output / "v4_4_voiceover_master.mp3"),
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source-pdf",
        type=Path,
        default=Path("docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/v4_4_audio_assets"))
    parser.add_argument("--speech-rate", type=float, default=140.0)
    parser.add_argument("--tts", action="store_true")
    parser.add_argument("--voice", default="es-MX-DaliaNeural")
    parser.add_argument("--rate", default="+0%")
    args = parser.parse_args()

    shots = extract_shots(args.source_pdf)
    stats = write_assets(shots, args.output_dir, args.speech_rate)
    if args.tts:
        asyncio.run(synthesize(shots, args.output_dir, args.voice, args.rate))
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"Assets: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
