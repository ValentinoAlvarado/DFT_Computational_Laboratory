from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIM_DIR = Path(__file__).resolve().parent
DATA_FILE = MANIM_DIR / "film_data.json"
OUTPUT = ROOT / "outputs" / "DFT_STUDIO_30MIN"
MEDIA = OUTPUT / "manim_media"
CLIP_DIR = OUTPUT / "clips"
CHAPTER_DIR = OUTPUT / "chapters"
FINAL_DIR = OUTPUT / "final"


def load_catalog() -> dict:
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_catalog(catalog: dict) -> None:
    clips = catalog["clips"]
    if len(clips) != 48:
        raise ValueError(f"Expected 48 clips, found {len(clips)}")
    if len(catalog["chapters"]) != 8:
        raise ValueError("Expected eight chapters")
    if catalog["target_duration_seconds"] != 1800:
        raise ValueError("Target duration must be exactly 1800 seconds")
    clip_ids = [clip["id"] for clip in clips]
    if len(clip_ids) != len(set(clip_ids)):
        raise ValueError("Clip IDs must be unique")
    chapter_ids = {
        clip_id
        for chapter in catalog["chapters"]
        for clip_id in chapter["clips"]
    }
    if set(clip_ids) != chapter_ids:
        raise ValueError("Chapter references and clip catalogue do not match")
    required = (
        "title",
        "subtitle",
        "equation",
        "stage1",
        "stage2",
        "stage3",
        "result",
        "evidence",
        "source",
        "narration",
        "visual",
    )
    for clip in clips:
        missing = [key for key in required if not clip.get(key)]
        if missing:
            raise ValueError(f"{clip['id']} is missing: {', '.join(missing)}")
    calculated = len(clips) * catalog["clip_duration_seconds"]
    if calculated != catalog["target_duration_seconds"]:
        raise ValueError(f"Clip durations total {calculated}, not 1800 seconds")
    print("Storyboard validated: 48 clips × 37.5 s = 30:00 exactly.")


def run(command: list[str], *, env: dict[str, str] | None = None) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def locate_video(scene_name: str) -> Path:
    matches = list((MEDIA / "videos").rglob(f"{scene_name}.mp4"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected one MP4 for {scene_name}; found {len(matches)}"
        )
    return matches[0]


def probe_duration(path: Path) -> float:
    output = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        cwd=ROOT,
        text=True,
    ).strip()
    return float(output)


def concat_mp4(files: list[Path], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    list_file = destination.with_suffix(".concat.txt")
    lines = [
        f"file '{str(path.resolve()).replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'"
        for path in files
    ]
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(destination),
        ]
    )
    list_file.unlink(missing_ok=True)


def write_narration(catalog: dict) -> None:
    target = OUTPUT / "storyboard"
    target.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Guion de narración — DFT-STUDIO",
        "",
        "Guion sincronizado por clip. El MP4 es visual y no contiene voz sintética.",
        "Las locuciones quedan preparadas para grabación y mezcla posterior.",
        "",
    ]
    clip_map = {clip["id"]: clip for clip in catalog["clips"]}
    for chapter in catalog["chapters"]:
        lines.extend(
            [
                f"## Capítulo {chapter['number']:02d} — {chapter['title']}",
                "",
            ]
        )
        for clip_id in chapter["clips"]:
            clip = clip_map[clip_id]
            lines.extend(
                [
                    f"### {clip['id']} — {clip['title']}",
                    f"**Fuente / alcance:** {clip['source']} · {clip['evidence']}",
                    "",
                    clip["narration"],
                    "",
                ]
            )
    (target / "NARRATION_SCRIPT.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )
    (target / "FILM_CATALOG.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def render_all(catalog: dict) -> None:
    for directory in (OUTPUT, MEDIA, CLIP_DIR, CHAPTER_DIR, FINAL_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    additions = f"{MANIM_DIR}{os.pathsep}{ROOT / 'src'}"
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = additions + (
        os.pathsep + existing if existing else ""
    )

    modules = [
        "chapter_01_foundations.py",
        "chapter_02_theorems.py",
        "chapter_03_spectral.py",
        "chapter_04_power_machines.py",
        "chapter_05_biomedical.py",
        "chapter_06_imaging.py",
        "chapter_07_pde_graphs.py",
        "chapter_08_z_transform.py",
    ]
    chapter_videos: list[Path] = []
    all_clips: list[Path] = []

    for chapter, module_name in zip(
        catalog["chapters"],
        modules,
        strict=True,
    ):
        scene_names = chapter["clips"]
        module_path = MANIM_DIR / module_name
        command = [
            sys.executable,
            "-m",
            "manim",
            "-qh",
            "--disable_caching",
            "--media_dir",
            str(MEDIA),
            str(module_path),
            *scene_names,
        ]
        run(command, env=env)

        chapter_clips = []
        for clip_id in scene_names:
            rendered = locate_video(clip_id)
            duration = probe_duration(rendered)
            if abs(duration - 37.5) > 0.08:
                raise RuntimeError(
                    f"{clip_id} duration is {duration:.3f}, expected 37.5 s"
                )
            destination = CLIP_DIR / f"{clip_id}.mp4"
            shutil.copy2(rendered, destination)
            chapter_clips.append(destination)
            all_clips.append(destination)

        chapter_path = CHAPTER_DIR / (
            f"CH{chapter['number']:02d}_CHAPTER.mp4"
        )
        concat_mp4(chapter_clips, chapter_path)
        chapter_duration = probe_duration(chapter_path)
        print(
            f"Chapter {chapter['number']:02d} ready: "
            f"{chapter_duration:.3f} s"
        )
        chapter_videos.append(chapter_path)

    final_video = (
        FINAL_DIR / "DFT_STUDIO_SCIENTIFIC_FILM_30MIN_1080P60.mp4"
    )
    concat_mp4(chapter_videos, final_video)
    duration = probe_duration(final_video)
    print(f"Final duration: {duration:.3f} seconds")
    if abs(duration - 1800.0) > 0.15:
        raise RuntimeError(
            f"Final video is not 30:00; duration={duration:.3f} s"
        )

    clips_zip = OUTPUT / "DFT_STUDIO_48_INDIVIDUAL_CLIPS_1080P60.zip"
    with zipfile.ZipFile(
        clips_zip,
        "w",
        compression=zipfile.ZIP_STORED,
    ) as archive:
        for clip in all_clips:
            archive.write(clip, arcname=f"clips/{clip.name}")

    write_narration(catalog)
    manifest = {
        "final_video": str(final_video.relative_to(ROOT)),
        "duration_seconds": duration,
        "fps": 60,
        "resolution": "1920x1080",
        "clip_count": len(all_clips),
        "chapter_count": len(chapter_videos),
        "chapters": [
            str(path.relative_to(ROOT)) for path in chapter_videos
        ],
        "clips_zip": str(clips_zip.relative_to(ROOT)),
    }
    (OUTPUT / "DELIVERY_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render and assemble the DFT-STUDIO scientific film."
    )
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    catalog = load_catalog()
    validate_catalog(catalog)
    if not args.validate_only:
        if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
            raise RuntimeError("ffmpeg and ffprobe must be installed")
        render_all(catalog)


if __name__ == "__main__":
    main()
