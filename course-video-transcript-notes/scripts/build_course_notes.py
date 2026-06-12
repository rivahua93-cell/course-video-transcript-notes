#!/usr/bin/env python3
"""Build Markdown course notes from a timestamped transcript and video screenshots."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass
class Segment:
    start: float
    end: float | None
    text: str


def parse_time(value: str) -> float:
    value = value.strip().replace(",", ".")
    parts = value.split(":")
    if len(parts) == 3:
        h, m, s = parts
    elif len(parts) == 2:
        h, m, s = "0", parts[0], parts[1]
    else:
        return float(value)
    return int(h) * 3600 + int(m) * 60 + float(s)


def fmt_time(seconds: float) -> str:
    seconds = max(0, float(seconds))
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def slug_time(seconds: float) -> str:
    return fmt_time(seconds).replace(":", "-")


def clean_text(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_srt_or_vtt(path: Path) -> list[Segment]:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n{2,}", raw)
    segments: list[Segment] = []
    time_re = re.compile(
        r"(?P<start>\d{1,2}:\d{2}:\d{2}[,.]\d{1,3}|\d{1,2}:\d{2}[,.]\d{1,3})\s*-->\s*"
        r"(?P<end>\d{1,2}:\d{2}:\d{2}[,.]\d{1,3}|\d{1,2}:\d{2}[,.]\d{1,3})"
    )
    for block in blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if not lines:
            continue
        match_index = next((i for i, line in enumerate(lines) if time_re.search(line)), None)
        if match_index is None:
            continue
        match = time_re.search(lines[match_index])
        if not match:
            continue
        text = clean_text(" ".join(lines[match_index + 1 :]))
        if text:
            segments.append(Segment(parse_time(match.group("start")), parse_time(match.group("end")), text))
    return segments


def parse_whisper_json(path: Path) -> list[Segment]:
    data = json.loads(path.read_text(encoding="utf-8"))
    raw_segments = data.get("segments", data if isinstance(data, list) else [])
    segments: list[Segment] = []
    for item in raw_segments:
        if not isinstance(item, dict):
            continue
        text = clean_text(str(item.get("text", "")))
        if text:
            segments.append(Segment(float(item.get("start", 0)), float(item.get("end", 0)), text))
    return segments


def parse_timestamped_txt(path: Path) -> list[Segment]:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    pattern = re.compile(r"\[(\d{1,2}:\d{2}(?::\d{2})?)\]\s*")
    matches = list(pattern.finditer(raw))
    if not matches:
        text = clean_text(raw)
        return [Segment(0, None, text)] if text else []
    segments: list[Segment] = []
    for i, match in enumerate(matches):
        start = parse_time(match.group(1))
        text_start = match.end()
        text_end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
        text = clean_text(raw[text_start:text_end])
        end = parse_time(matches[i + 1].group(1)) if i + 1 < len(matches) else None
        if text:
            segments.append(Segment(start, end, text))
    return segments


def load_segments(path: Path) -> list[Segment]:
    suffix = path.suffix.lower()
    if suffix in {".srt", ".vtt"}:
        return parse_srt_or_vtt(path)
    if suffix == ".json":
        return parse_whisper_json(path)
    return parse_timestamped_txt(path)


def choose_shot_times(segments: list[Segment], every: int, max_count: int) -> list[float]:
    if not segments:
        return []
    start = max(0, segments[0].start)
    end = max((seg.end or seg.start for seg in segments), default=start)
    if end <= start:
        return [start]
    times: list[float] = []
    cursor = start
    while cursor <= end and len(times) < max_count:
        nearest = min(segments, key=lambda seg: abs(seg.start - cursor))
        if not times or abs(nearest.start - times[-1]) > 30:
            times.append(nearest.start)
        cursor += every
    return times


def parse_shot_times(value: str | None) -> list[float] | None:
    if not value:
        return None
    return [parse_time(part) for part in value.split(",") if part.strip()]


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


def run_ffmpeg_screenshot(video: Path, timestamp: float, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        find_ffmpeg(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        fmt_time(timestamp),
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        "-y",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


def group_segments(segments: list[Segment], group_seconds: int) -> Iterable[list[Segment]]:
    bucket: list[Segment] = []
    bucket_start: float | None = None
    for seg in segments:
        if bucket_start is None:
            bucket_start = seg.start
        if bucket and seg.start - bucket_start >= group_seconds:
            yield bucket
            bucket = []
            bucket_start = seg.start
        bucket.append(seg)
    if bucket:
        yield bucket


def write_markdown(
    out_file: Path,
    title: str,
    segments: list[Segment],
    shot_map: dict[float, Path],
    group_seconds: int,
) -> None:
    lines: list[str] = [f"# {title}", ""]
    for idx, group in enumerate(group_segments(segments, group_seconds), start=1):
        start = group[0].start
        end = group[-1].end or group[-1].start
        lines += [f"## {idx}. {fmt_time(start)} - {fmt_time(end)}", ""]
        for shot_time, shot_path in sorted(shot_map.items()):
            if start <= shot_time <= end:
                rel = shot_path.relative_to(out_file.parent).as_posix()
                lines += [f"![{fmt_time(shot_time)}]({rel})", "", f"> 截图时间：{fmt_time(shot_time)}", ""]
        paragraph: list[str] = []
        for seg in group:
            paragraph.append(seg.text)
            if sum(len(p) for p in paragraph) >= 260:
                lines += ["".join(paragraph), ""]
                paragraph = []
        if paragraph:
            lines += ["".join(paragraph), ""]
    out_file.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Markdown course notes with timestamped screenshots.")
    parser.add_argument("--video", required=True, help="Path to the source video.")
    parser.add_argument("--transcript", required=True, help="Path to .srt/.vtt/.json/.txt transcript.")
    parser.add_argument("--out", required=True, help="Output directory.")
    parser.add_argument("--title", default=None, help="Course/video title.")
    parser.add_argument("--screenshot-every", type=int, default=240, help="Seconds between automatic screenshots.")
    parser.add_argument("--max-screenshots", type=int, default=30)
    parser.add_argument("--shot-times", default=None, help="Comma-separated timestamps, e.g. 00:02:10,00:07:45.")
    parser.add_argument("--group-seconds", type=int, default=420, help="Seconds per Markdown section scaffold.")
    parser.add_argument("--no-screenshots", action="store_true")
    args = parser.parse_args()

    video = Path(args.video).expanduser().resolve()
    transcript = Path(args.transcript).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()
    images_dir = out_dir / "images"
    out_dir.mkdir(parents=True, exist_ok=True)

    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    if not transcript.exists():
        raise SystemExit(f"Transcript not found: {transcript}")

    segments = load_segments(transcript)
    if not segments:
        raise SystemExit("No transcript segments found.")

    title = args.title or video.stem
    shot_times = parse_shot_times(args.shot_times) or choose_shot_times(
        segments, args.screenshot_every, args.max_screenshots
    )
    if args.no_screenshots:
        shot_times = []

    shot_map: dict[float, Path] = {}
    for timestamp in shot_times[: args.max_screenshots]:
        shot_path = images_dir / f"shot-{slug_time(timestamp)}.jpg"
        run_ffmpeg_screenshot(video, timestamp, shot_path)
        shot_map[timestamp] = shot_path

    notes_path = out_dir / "course-notes.md"
    write_markdown(notes_path, title, segments, shot_map, args.group_seconds)
    print(f"Wrote {notes_path}")
    print(f"Screenshots: {len(shot_map)}")


if __name__ == "__main__":
    main()
