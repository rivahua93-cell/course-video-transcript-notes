#!/usr/bin/env python3
"""Transcribe a local video/audio file with faster-whisper and write SRT + JSON."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def fmt_srt_time(seconds: float) -> str:
    seconds = max(0, float(seconds))
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError(
            "ffmpeg not found. Install ffmpeg or install imageio-ffmpeg in the active Python environment."
        ) from exc


def probe_duration(source: Path) -> float:
    import av

    with av.open(str(source)) as container:
        if container.duration:
            return float(container.duration / av.time_base)
        durations = []
        for stream in container.streams:
            if stream.duration and stream.time_base:
                durations.append(float(stream.duration * stream.time_base))
        if durations:
            return max(durations)
    raise RuntimeError(f"Could not determine media duration: {source}")


def extract_audio_chunk(source: Path, chunk_dir: Path, offset: int, chunk_seconds: int, index: int) -> Path:
    chunk_dir.mkdir(parents=True, exist_ok=True)
    out_path = chunk_dir / f"chunk-{index:04d}.wav"
    cmd = [
        find_ffmpeg(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        str(offset),
        "-i",
        str(source),
        "-t",
        str(chunk_seconds),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-y",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe video/audio using faster-whisper.")
    parser.add_argument("--input", required=True, help="Input MP4/MOV/MKV/audio path.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--model", default="small", help="Whisper model size or local path. Default: small.")
    parser.add_argument("--language", default="zh", help="Language code. Default: zh.")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda", "auto"])
    parser.add_argument("--compute-type", default="int8", help="Default int8 for CPU.")
    parser.add_argument("--chunk-seconds", type=int, default=300, help="Split audio before transcribing.")
    parser.add_argument("--keep-chunks", action="store_true")
    args = parser.parse_args()

    from faster_whisper import WhisperModel

    source = Path(args.input).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        raise SystemExit(f"Input not found: {source}")

    device = "cuda" if args.device == "cuda" else "cpu"
    model = WhisperModel(args.model, device=device, compute_type=args.compute_type)
    segments = []
    srt_lines = []
    info_payload = {}
    temp_root = out_dir / "_audio_chunks" if args.keep_chunks else Path(tempfile.mkdtemp(prefix="course-video-chunks-"))
    chunk_dir = temp_root / "chunks"
    duration = probe_duration(source)
    total_chunks = max(1, int((duration + args.chunk_seconds - 1) // args.chunk_seconds))

    for chunk_index in range(total_chunks):
        offset = chunk_index * args.chunk_seconds
        chunk = extract_audio_chunk(source, chunk_dir, offset, args.chunk_seconds, chunk_index)
        print(f"Transcribing chunk {chunk_index + 1}/{total_chunks} at +{offset}s: {chunk.name}", flush=True)
        segments_iter, info = model.transcribe(
            str(chunk),
            language=args.language,
            vad_filter=True,
            beam_size=5,
            word_timestamps=False,
        )
        if not info_payload:
            info_payload = {
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
            }
        for seg in segments_iter:
            text = seg.text.strip()
            if not text:
                continue
            idx = len(segments) + 1
            start = float(seg.start) + offset
            end = float(seg.end) + offset
            item = {"id": idx, "start": start, "end": end, "text": text}
            segments.append(item)
            srt_lines += [str(idx), f"{fmt_srt_time(start)} --> {fmt_srt_time(end)}", text, ""]

    (out_dir / "transcript.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    (out_dir / "transcript.json").write_text(
        json.dumps(
            {
                "source": str(source),
                **info_payload,
                "segments": segments,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {out_dir / 'transcript.srt'}")
    print(f"Wrote {out_dir / 'transcript.json'}")


if __name__ == "__main__":
    main()
