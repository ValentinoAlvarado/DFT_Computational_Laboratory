"""Bounded parallel, resumable execution of independent frame chunks."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence


@dataclass(frozen=True, slots=True)
class FrameChunk:
    index: int
    start_frame: int
    end_frame: int

    @property
    def frame_count(self) -> int:
        return self.end_frame - self.start_frame


@dataclass(frozen=True, slots=True)
class ChunkPlan:
    total_frames: int
    chunk_size: int

    def __post_init__(self) -> None:
        if self.total_frames <= 0 or self.chunk_size <= 0:
            raise ValueError("total_frames and chunk_size must be positive.")

    @property
    def chunks(self) -> tuple[FrameChunk, ...]:
        return tuple(
            FrameChunk(index, start, min(start + self.chunk_size, self.total_frames))
            for index, start in enumerate(range(0, self.total_frames, self.chunk_size))
        )


@dataclass(frozen=True, slots=True)
class RenderJob:
    chunk: FrameChunk
    command: tuple[str, ...]
    output_path: Path
    expected_width: int | None = None
    expected_height: int | None = None
    fps: int | None = None
    working_directory: Path | None = None


@dataclass(frozen=True, slots=True)
class RenderJobResult:
    chunk_index: int
    output_path: Path
    status: str
    elapsed_seconds: float
    frame_count: int


class RenderFarmError(RuntimeError):
    """Raised when one or more independent chunk jobs fail."""


Validator = Callable[[RenderJob], tuple[str, ...]]


class ChunkedRenderFarm:
    """Run independent chunk commands concurrently with bounded resources.

    Each chunk is a separate subprocess. This isolates animation state, avoids
    Python GIL contention in the supervising process and makes failed chunks
    individually repeatable. Existing valid chunks are skipped on resume.
    """

    def __init__(self, max_workers: int | None = None, resume: bool = True) -> None:
        detected = os.cpu_count() or 2
        self.max_workers = max(1, min(max_workers or max(1, detected // 2), detected))
        self.resume = resume

    def run(
        self,
        jobs: Sequence[RenderJob],
        validator: Validator | None = None,
    ) -> tuple[RenderJobResult, ...]:
        if not jobs:
            raise ValueError("At least one render job is required.")
        indices = [job.chunk.index for job in jobs]
        if len(set(indices)) != len(indices):
            raise ValueError("Chunk indices must be unique.")
        check = validator or basic_output_validator
        results: list[RenderJobResult] = []
        pending = []
        for job in jobs:
            if self.resume and job.output_path.is_file() and not check(job):
                results.append(RenderJobResult(job.chunk.index, job.output_path, "skipped", 0.0, job.chunk.frame_count))
            else:
                pending.append(job)
        failures: list[str] = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self._run_one, job, check): job for job in pending}
            for future in as_completed(futures):
                job = futures[future]
                try:
                    results.append(future.result())
                except Exception as exc:
                    failures.append(f"chunk {job.chunk.index}: {exc}")
        if failures:
            raise RenderFarmError("Render farm failed:\n" + "\n".join(sorted(failures)))
        results.sort(key=lambda item: item.chunk_index)
        return tuple(results)

    @staticmethod
    def _run_one(job: RenderJob, validator: Validator) -> RenderJobResult:
        import time

        job.output_path.parent.mkdir(parents=True, exist_ok=True)
        started = time.perf_counter()
        completed = subprocess.run(
            job.command,
            cwd=job.working_directory or job.output_path.parent,
            capture_output=True,
            text=True,
            check=False,
        )
        elapsed = time.perf_counter() - started
        log_path = job.output_path.with_suffix(job.output_path.suffix + ".log")
        log_path.write_text(
            completed.stdout + ("\n--- STDERR ---\n" if completed.stderr else "") + completed.stderr,
            encoding="utf-8",
        )
        if completed.returncode != 0:
            raise RenderFarmError(
                f"command exited {completed.returncode}; see {log_path}: {completed.stderr[-1200:]}"
            )
        errors = validator(job)
        if errors:
            raise RenderFarmError("; ".join(errors))
        return RenderJobResult(job.chunk.index, job.output_path, "rendered", elapsed, job.chunk.frame_count)


def basic_output_validator(job: RenderJob) -> tuple[str, ...]:
    if not job.output_path.is_file():
        return (f"output does not exist: {job.output_path}",)
    if job.output_path.stat().st_size <= 0:
        return (f"output is empty: {job.output_path}",)
    return ()


def ffprobe_frame_validator(ffprobe: str = "ffprobe") -> Validator:
    """Build a validator checking frame count, dimensions and rational frame rate."""

    def validate(job: RenderJob) -> tuple[str, ...]:
        errors = list(basic_output_validator(job))
        if errors:
            return tuple(errors)
        command = [
            ffprobe, "-v", "error", "-count_frames", "-select_streams", "v:0",
            "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate",
            "-of", "json", str(job.output_path),
        ]
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            return (f"ffprobe failed: {completed.stderr[-800:]}",)
        try:
            streams = json.loads(completed.stdout)["streams"]
            video = streams[0]
            actual_frames = int(video["nb_read_frames"])
            actual_width, actual_height = int(video["width"]), int(video["height"])
            rate_num, rate_den = (int(value) for value in video["r_frame_rate"].split("/"))
        except (KeyError, IndexError, ValueError, TypeError, json.JSONDecodeError) as exc:
            return (f"ffprobe response is incomplete: {exc}",)
        if actual_frames != job.chunk.frame_count:
            errors.append(f"frame count {actual_frames} != expected {job.chunk.frame_count}")
        if job.expected_width is not None and actual_width != job.expected_width:
            errors.append(f"width {actual_width} != expected {job.expected_width}")
        if job.expected_height is not None and actual_height != job.expected_height:
            errors.append(f"height {actual_height} != expected {job.expected_height}")
        if job.fps is not None and rate_num != job.fps * rate_den:
            errors.append(f"frame rate {rate_num}/{rate_den} != expected {job.fps}")
        return tuple(errors)

    return validate


def jobs_for_chunk_script(
    script: str | Path,
    plan: ChunkPlan,
    output_directory: str | Path,
    output_pattern: str,
    extra_args: Sequence[str] = (),
    python_executable: str = sys.executable,
    chunk_flag: str = "--chunk-index",
    expected_width: int | None = None,
    expected_height: int | None = None,
    fps: int | None = None,
    working_directory: str | Path | None = None,
) -> tuple[RenderJob, ...]:
    """Create subprocess jobs for scripts exposing a zero-based chunk-index flag."""

    script_path = Path(script).resolve()
    output_root = Path(output_directory).resolve()
    jobs = []
    for chunk in plan.chunks:
        output = output_root / output_pattern.format(index=chunk.index, start=chunk.start_frame, end=chunk.end_frame)
        command = (python_executable, str(script_path), chunk_flag, str(chunk.index), *extra_args)
        cwd = Path(working_directory).resolve() if working_directory is not None else script_path.parent
        jobs.append(RenderJob(chunk, command, output, expected_width, expected_height, fps, cwd))
    return tuple(jobs)
