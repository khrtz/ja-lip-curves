from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from .curves import Phone, build_curves, read_textgrid


def align_mfa(args) -> tuple[list[Phone], float]:
    with tempfile.TemporaryDirectory(prefix="ja-lip-curves-") as tmp:
        out = Path(tmp) / "aligned.TextGrid"
        workspace = Path(tmp) / "mfa-work"
        workspace.mkdir()
        command = [
            args.mfa,
            "align_one",
            str(args.audio.resolve()),
            str(args.script.resolve()),
            args.dictionary,
            args.acoustic,
            str(out),
            "--output_format",
            "long_textgrid",
            "--temporary_directory",
            str(workspace),
        ]
        if args.g2p:
            command.extend(("--g2p_model_path", args.g2p))
        subprocess.run(command, check=True)
        return read_textgrid(out, args.tier)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Japanese mouth curves for VRM or Godot.")
    modes = parser.add_subparsers(dest="mode", required=True)
    grid = modes.add_parser("textgrid", help="Convert an existing MFA/Praat phone tier")
    grid.add_argument("input", type=Path)
    phones = modes.add_parser("phones", help="Convert a JSON file of phone intervals")
    phones.add_argument("input", type=Path)
    align = modes.add_parser("align", help="Run Montreal Forced Aligner on a WAV and transcript first")
    align.add_argument("audio", type=Path)
    align.add_argument("script", type=Path)
    align.add_argument("--mfa", default="mfa")
    align.add_argument("--dictionary", default="japanese_mfa")
    align.add_argument("--acoustic", default="japanese_mfa")
    align.add_argument("--g2p", default="japanese_mfa")
    for mode in (grid, phones, align):
        mode.add_argument("output", type=Path)
        mode.add_argument("--fps", type=int, default=60)
        mode.add_argument("--transition", type=float, default=0.065)
    for mode in (grid, align):
        mode.add_argument("--tier")
    args = parser.parse_args()
    try:
        if args.mode == "align":
            events, seconds = align_mfa(args)
        elif args.mode == "textgrid":
            events, seconds = read_textgrid(args.input, args.tier)
        else:
            payload = json.loads(args.input.read_text(encoding="utf-8"))
            events, seconds = [Phone(**row) for row in payload["phones"]], payload["duration"]
        curves = build_curves(events, seconds, fps=args.fps, transition=args.transition)
        args.output.write_text(json.dumps(curves, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (KeyError, OSError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(f"{len(curves['frames'])} frames in {seconds:.3f}s")


if __name__ == "__main__":
    main()
