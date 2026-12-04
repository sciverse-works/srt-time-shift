# SRT Time Shift

Fix subtitle timing by shifting every cue in an SRT file. Requires Python 3.10 or later. No third-party dependencies.

Delay subtitles by 1.5 seconds:

```sh
python srt_time_shift.py input.srt delayed.srt --offset-ms 1500
```

Show subtitles 750 milliseconds earlier:

```sh
python srt_time_shift.py input.srt earlier.srt --offset-ms -750
```

Input files must use UTF-8, with or without a BOM. Cues that end at or before zero are dropped. Cues that cross zero start at zero. Cue numbers are regenerated, and subtitle text is preserved. The destination must be a new file. Malformed input is reported before the destination is created.

Licensed under MIT.
