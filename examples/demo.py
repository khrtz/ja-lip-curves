import json
from pathlib import Path

from ja_lip_curves import Phone, build_curves

source = json.loads(Path(__file__).with_name("ohayou.json").read_text(encoding="utf-8"))
curves = build_curves([Phone(**row) for row in source["phones"]], source["duration"])
print(f"{len(curves['frames'])} samples for {curves['duration']} seconds")
