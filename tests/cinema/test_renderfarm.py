import sys

from dft_studio.cinema.renderfarm import (
    ChunkPlan,
    ChunkedRenderFarm,
    RenderJob,
)


def test_chunk_plan_covers_all_frames_without_gaps() -> None:
    chunks = ChunkPlan(total_frames=101, chunk_size=48).chunks
    assert [(item.start_frame, item.end_frame) for item in chunks] == [(0, 48), (48, 96), (96, 101)]
    assert sum(item.frame_count for item in chunks) == 101


def test_render_farm_executes_independent_subprocess_chunks_and_resumes(tmp_path) -> None:
    chunks = ChunkPlan(total_frames=9, chunk_size=4).chunks
    jobs = []
    for chunk in chunks:
        output = tmp_path / f"chunk-{chunk.index}.ok"
        command = (
            sys.executable,
            "-c",
            "from pathlib import Path; import sys; Path(sys.argv[1]).write_text('ready')",
            str(output),
        )
        jobs.append(RenderJob(chunk, command, output))
    farm = ChunkedRenderFarm(max_workers=2, resume=True)
    first = farm.run(jobs)
    second = farm.run(jobs)
    assert [item.status for item in first] == ["rendered", "rendered", "rendered"]
    assert [item.status for item in second] == ["skipped", "skipped", "skipped"]
    assert [item.frame_count for item in first] == [4, 4, 1]
