import argparse
import subprocess
import sys
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert .mov (HEVC) videos to .mp4 (H.264) for editing."
    )
    parser.add_argument(
        "input_path",
        help="Path to a .mov file or a directory containing .mov files.",
    )
    parser.add_argument(
        "output_dir",
        help="Existing directory where converted .mp4 files will be placed.",
    )
    return parser.parse_args()


def collect_mov_files(input_path: Path):
    if input_path.is_file():
        if input_path.suffix.lower() != ".mov":
            raise ValueError(f"Input file is not .mov: {input_path}")
        return [input_path]

    if input_path.is_dir():
        return sorted(p for p in input_path.iterdir() if p.suffix.lower() == ".mov")

    raise ValueError(f"Input path does not exist: {input_path}")


def convert_file(ffmpeg_exe: str, input_file: Path, output_file: Path):
    cmd = [
        ffmpeg_exe,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(input_file),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "22",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(output_file),
    ]
    subprocess.run(cmd, check=True)


def main():
    args = parse_args()
    input_path = Path(args.input_path)
    output_dir = Path(args.output_dir)

    if not output_dir.exists() or not output_dir.is_dir():
        print(f"Output directory does not exist: {output_dir}")
        return 2

    try:
        mov_files = collect_mov_files(input_path)
    except ValueError as exc:
        print(str(exc))
        return 2

    if not mov_files:
        print(f"No .mov files found in: {input_path}")
        return 0

    ffmpeg_exe = get_ffmpeg_exe()
    errors = 0

    for mov_file in mov_files:
        output_file = output_dir / f"{mov_file.stem}.mp4"
        if output_file.exists():
            print(f"Skipping (already exists): {output_file}")
            continue
        try:
            convert_file(ffmpeg_exe, mov_file, output_file)
            print(f"Converted: {mov_file.name} -> {output_file.name}")
        except subprocess.CalledProcessError as exc:
            errors += 1
            print(f"Failed: {mov_file.name} ({exc})")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
