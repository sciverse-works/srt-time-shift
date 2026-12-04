"""Shift the timing of an SRT subtitle file by a signed millisecond offset."""

import argparse
from pathlib import Path
import re


TIMESTAMP = r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING_LINE = re.compile(rf"({TIMESTAMP})([ \t]+-->[ \t]+)({TIMESTAMP})([^\n]*)")


def milliseconds(timestamp: str) -> int:
    hours, minutes, seconds, fraction = map(int, re.split("[:,]", timestamp))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + fraction


def timestamp(value: int) -> str:
    seconds, fraction = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{fraction:03}"


def shift_subtitles(text: str, offset: int) -> str:
    cues = re.split(r"\n[ \t]*\n+", text.strip("\n"))
    shifted = []
    for index, cue in enumerate(cues, start=1):
        lines = cue.split("\n")
        match = TIMING_LINE.fullmatch(lines[1]) if len(lines) >= 3 else None
        if match is None or not re.fullmatch(r"[0-9]+", lines[0].strip()):
            raise ValueError(f"Invalid SRT cue in block {index}")
        start, separator, end, suffix = match.groups()
        start_ms = milliseconds(start) + offset
        end_ms = milliseconds(end) + offset
        if end_ms <= start_ms:
            raise ValueError(f"End time must follow start time in block {index}")
        if end_ms <= 0:
            continue
        lines[0] = str(len(shifted) + 1)
        lines[1] = f"{timestamp(max(0, start_ms))}{separator}{timestamp(end_ms)}{suffix}"
        shifted.append("\n".join(lines))
    return "\n\n".join(shifted) + ("\n" if shifted else "")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--offset-ms", type=int, required=True, help="signed shift in milliseconds")
    args = parser.parse_args()

    try:
        result = shift_subtitles(args.input.read_text(encoding="utf-8-sig"), args.offset_ms)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(result)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
