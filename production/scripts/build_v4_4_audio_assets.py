from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import textwrap
from pathlib import Path
from typing import Any

import fitz

EXPECTED_SHA256 = (
    "3c2b9e041f731d75b263da60e393e6f7f85ed6134dc1b0e3093093097c1b490d"
)
OFFICIAL_WORDS = 6384
OFFICIAL_NARRATION_SECONDS = 2736.0
DEMONSTRATIONS_SECONDS = 240.0
TRANSITIONS_SECONDS = 120.0
TOTAL_TARGET_SECONDS = 3096.0
SHOT_PATTERN = re.compile(r"(?m)^\s*(M\d+\.\d+)\s*[—–-]\s*(.+?)\s*$")
SCENE_PATTERN = re.compile(r"(?m)^\s*Escena\s+(\d+):\s*(.+?)\s*$")
WORD_PATTERN = re.compile(
    r"\b[\wÁÉÍÓÚÜÑáéíóúüñ]+(?:[’'/-][\wÁÉÍÓÚÜÑáéíóúüñ]+)*\b"
)


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def get_field(
    block: str,
    label: str,
    next_label: str | None = None,
) -> str:
    start = block.find(label)
    if start < 0:
        return ""
    start += len(label)
    end = block.find(next_label, start) if next_label else -1
    return clean(block[start:end] if end >= 0 else block[start:])


def extract_shots(pdf_path: Path) -> list[dict[str, Any]]:
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            f"Source PDF checksum mismatch. Expected {EXPECTED_SHA256}; got {digest}."
        )

    pdf = fitz.open(pdf_path)
    if len(pdf) != 24:
        raise ValueError(f"Expected 24 pages; found {len(pdf)}.")

    pages = [page.get_text(sort=True) for page in pdf]
    page_ranges: list[tuple[int, int]] = []
    page_offset = 0
    for page_text in pages:
        page_ranges.append((page_offset, page_offset + len(page_text)))
        page_offset += len(page_text) + 1

    full_text = "\n".join(pages)
    headings = list(SHOT_PATTERN.finditer(full_text))
    if len(headings) != 52:
        raise ValueError(f"Expected 52 shot headings; found {len(headings)}.")

    scene_headings = list(SCENE_PATTERN.finditer(full_text))
    if len(scene_headings) != 12:
        raise ValueError(
            f"Expected 12 scene headings; found {len(scene_headings)}."
        )

    shots: list[dict[str, Any]] = []
    for index, match in enumerate(headings):
        end = (
            headings[index + 1].start()
            if index + 1 < len(headings)
            else len(full_text)
        )
        block = full_text[match.start() : end]
        locution_field = get_field(block, "Locución:")
        opening = locution_field.find("«")
        closing = (
            locution_field.find("»", opening + 1) if opening >= 0 else -1
        )
        if opening < 0 or closing < 0:
            raise ValueError(
                f"Could not extract exact quoted narration for {match.group(1)}."
            )

        narration = clean(locution_field[opening + 1 : closing])
        if not narration:
            raise ValueError(f"Empty narration for {match.group(1)}.")

        page_number = next(
            (
                page_index + 1
                for page_index, (page_start, page_end) in enumerate(page_ranges)
                if page_start <= match.start() < page_end
            ),
            None,
        )
        scene_match = next(
            (
                scene
                for scene in reversed(scene_headings)
                if scene.start() < match.start()
            ),
            None,
        )
        if scene_match is None:
            raise ValueError(f"Scene not found for {match.group(1)}.")

        shots.append(
            {
                "shot_id": match.group(1),
                "title": clean(match.group(2)),
                "source_page": page_number,
                "scene_id": f"S{int(scene_match.group(1)):02d}",
                "scene_title": clean(scene_match.group(2)),
                "traceability": get_field(
                    block,
                    "Trazabilidad y Categorías:",
                    "Visualización y Cámara:",
                ),
                "visual_direction": get_field(
                    block,
                    "Visualización y Cámara:",
                    "Ecuaciones y Datos Verificados:",
                ),
                "equations_and_verified_data": get_field(
                    block,
                    "Ecuaciones y Datos Verificados:",
                    "Locución:",
                ),
                "narration": narration,
                "word_count_whitespace": len(narration.split()),
                "word_count_lexical": len(WORD_PATTERN.findall(narration)),
            }
        )

    return shots


def srt_time(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def make_srt(shots: list[dict[str, Any]], speech_rate: float) -> str:
    cues: list[str] = []
    cue_number = 1
    cursor = 0.0
    seconds_per_word = 60.0 / speech_rate

    for shot in shots:
        tokens = shot["narration"].split()
        shot_duration = len(tokens) * seconds_per_word
        for offset in range(0, len(tokens), 11):
            chunk = tokens[offset : offset + 11]
            cue_duration = shot_duration * len(chunk) / max(1, len(tokens))
            text = textwrap.fill(" ".join(chunk), width=42)
            cues.append(
                f"{cue_number}\n"
                f"{srt_time(cursor)} --> {srt_time(cursor + cue_duration)}\n"
                f"{text}\n"
            )
            cursor += cue_duration
            cue_number += 1

    return "\n".join(cues)


def write_assets(
    shots: list[dict[str, Any]],
    output: Path,
    speech_rate: float,
) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    total_whitespace = sum(shot["word_count_whitespace"] for shot in shots)
    total_lexical = sum(shot["word_count_lexical"] for shot in shots)
    narration_seconds = total_whitespace * 60.0 / speech_rate

    markdown = [
        "# DFT-STUDIO V4.4 — Libreto de locución por plano",
        "",
        "Fuente: PDF maestro V4.4 de 24 páginas.",
        "Los textos hablados se transcriben literalmente de cada campo «Locución».",
        "La grabación o interpretación vocal se realiza como pista independiente.",
        "",
        f"- Planos extraídos: {len(shots)}",
        f"- Palabras por separación de espacios: {total_whitespace:,}",
        f"- Palabras declaradas por el PDF: {OFFICIAL_WORDS:,}",
        f"- Diferencia: {total_whitespace - OFFICIAL_WORDS:+,}",
        f"- Ritmo de referencia: {speech_rate:g} palabras/minuto",
        f"- Duración estimada de voz: {narration_seconds:.3f} s",
        "- Los tiempos son estimaciones textuales, no mediciones de audio grabado.",
        "",
    ]

    manifest_shots = []
    cursor = 0.0
    for shot in shots:
        duration = shot["word_count_whitespace"] * 60.0 / speech_rate
        start = cursor
        end = start + duration
        cursor = end
        item = {
            **shot,
            "recording_file": (
                f"audio/voiceover/{shot['shot_id'].replace('.', '_')}.wav"
            ),
            "estimated_speech_start_seconds": round(start, 3),
            "estimated_speech_end_seconds": round(end, 3),
            "estimated_speech_duration_seconds": round(duration, 3),
            "recording_status": "NOT_RECORDED",
        }
        manifest_shots.append(item)

        markdown.extend(
            [
                f"## {shot['shot_id']} — {shot['title']}",
                "",
                f"**Escena:** {shot['scene_id']} — {shot['scene_title']}",
                f"**Página fuente:** {shot['source_page']}",
                f"**Palabras:** {shot['word_count_whitespace']}",
                f"**Duración estimada a {speech_rate:g} ppm:** {duration:.2f} s",
                "",
                "### Texto hablado — transcripción literal",
                "",
                shot["narration"],
                "",
                "### Visualización y cámara — PDF",
                "",
                shot["visual_direction"],
                "",
                "### Ecuaciones y datos verificados — PDF",
                "",
                shot["equations_and_verified_data"],
                "",
                "---",
                "",
            ]
        )

    (output / "v4_4_narration_master.md").write_text(
        "\n".join(markdown),
        encoding="utf-8",
    )
    (output / "v4_4_narration_estimated.srt").write_text(
        make_srt(shots, speech_rate),
        encoding="utf-8-sig",
    )

    timeline = {
        "schema_version": "1.0.0-draft",
        "source_pdf": "docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf",
        "source_sha256": EXPECTED_SHA256,
        "source_pages": 24,
        "shot_count": len(shots),
        "speech_rate_reference_wpm": speech_rate,
        "official_declared_words": OFFICIAL_WORDS,
        "extracted_words_whitespace": total_whitespace,
        "extracted_words_lexical": total_lexical,
        "word_count_discrepancy": total_whitespace - OFFICIAL_WORDS,
        "estimated_narration_seconds": round(narration_seconds, 3),
        "official_narration_seconds": OFFICIAL_NARRATION_SECONDS,
        "demonstration_budget_seconds": DEMONSTRATIONS_SECONDS,
        "demonstration_allocation": "NOT_ASSIGNED_BY_SOURCE_PDF",
        "transition_budget_seconds": TRANSITIONS_SECONDS,
        "transition_allocation": "10_SECONDS_AFTER_EACH_OF_12_SCENES",
        "official_total_target_seconds": TOTAL_TARGET_SECONDS,
        "estimated_total_from_extracted_words_and_budgets": round(
            narration_seconds + DEMONSTRATIONS_SECONDS + TRANSITIONS_SECONDS,
            3,
        ),
        "recorded_audio_duration_seconds": None,
        "final_video_duration_seconds": None,
        "shots": manifest_shots,
    }
    (output / "v4_4_narration_manifest.json").write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    with (output / "v4_4_narration_wordcount.csv").open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "shot_id",
                "scene_id",
                "title",
                "source_page",
                "words_whitespace",
                "words_lexical",
                "estimated_speech_seconds",
            ]
        )
        for shot in manifest_shots:
            writer.writerow(
                [
                    shot["shot_id"],
                    shot["scene_id"],
                    shot["title"],
                    shot["source_page"],
                    shot["word_count_whitespace"],
                    shot["word_count_lexical"],
                    shot["estimated_speech_duration_seconds"],
                ]
            )

    return {
        "shots": len(shots),
        "official_words": OFFICIAL_WORDS,
        "extracted_words": total_whitespace,
        "word_count_discrepancy": total_whitespace - OFFICIAL_WORDS,
        "estimated_narration_seconds": round(narration_seconds, 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract the source-faithful V4.4 narration and shot directions."
    )
    parser.add_argument(
        "--source-pdf",
        type=Path,
        default=Path("docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/v4_4_audio_assets"),
    )
    parser.add_argument("--speech-rate", type=float, default=140.0)
    args = parser.parse_args()

    if args.speech_rate <= 0:
        parser.error("--speech-rate must be greater than zero.")

    shots = extract_shots(args.source_pdf)
    stats = write_assets(shots, args.output_dir, args.speech_rate)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"Assets: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
