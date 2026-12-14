from argparse import Namespace

import pytest

from ja_lip_curves import Phone, build_curves, read_textgrid
from ja_lip_curves.cli import align_mfa


def grid(tier="phones"):
    return f'''File type = "ooTextFile"
Object class = "TextGrid"
xmin = 0
xmax = 1.10
tiers? <exists>
size = 1
item []:
    item [1]:
        class = "IntervalTier"
        name = "{tier}"
        xmin = 0
        xmax = 1.10
        intervals: size = 2
        intervals [1]:
            xmin = 0
            xmax = 0.15
            text = ""
        intervals [2]:
            xmin = 0.15
            xmax = 1.10
            text = "ɯː"
'''


def test_reads_phone_tier_and_preserves_duration(tmp_path):
    path = tmp_path / "source.TextGrid"
    path.write_text(grid("Speaker 1 - phones"), encoding="utf-16")
    phones, duration = read_textgrid(path)
    assert phones[1] == Phone(0.15, 1.1, "ɯː")
    output = build_curves(phones, duration, fps=30)
    assert output["frames"][0]["weights"]["rest"] == 1
    assert output["frames"][-1]["time"] == 1.1
    assert output["frames"][-1]["weights"]["ou"] == 1
    with pytest.raises(ValueError, match="phone tier"):
        read_textgrid(path, "words")


def test_closures_and_breaths_stay_closed_at_boundary():
    phones = [Phone(0, 0.2, "a"), Phone(0.2, 0.4, "p"), Phone(0.4, 0.6, "o"), Phone(0.6, 0.8, "br")]
    frames = build_curves(phones, 0.83, fps=100)["frames"]
    for i in (20, 25, 39, 60, 65, 83):
        assert frames[i]["weights"]["rest"] == 1
    assert frames[50]["weights"]["oh"] == 1
    assert all(sum(frame["weights"].values()) == pytest.approx(1) for frame in frames)


def test_align_wrapper_invokes_mfa_and_consumes_textgrid(monkeypatch, tmp_path):
    from pathlib import Path

    def run(command, *, check):
        assert check and command[:2] == ["fake-mfa", "align_one"]
        assert command[7:10] == ["--output_format", "long_textgrid", "--temporary_directory"]
        assert Path(command[10]).is_dir() and Path(command[10]).parent == Path(command[6]).parent
        assert command[11:] == ["--g2p_model_path", "japanese_mfa"]
        Path(command[6]).write_text(grid(), encoding="utf-8")

    monkeypatch.setattr("ja_lip_curves.cli.subprocess.run", run)
    args = Namespace(
        mfa="fake-mfa",
        audio=tmp_path / "take.wav",
        script=tmp_path / "take.txt",
        tier=None,
        dictionary="japanese_mfa",
        acoustic="japanese_mfa",
        g2p="japanese_mfa",
    )
    assert align_mfa(args)[1] == 1.1


def test_overlapping_phones_rejected():
    with pytest.raises(ValueError, match="overlap"):
        build_curves([Phone(0, 0.4, "a"), Phone(0.3, 0.6, "i")], 1)
