# Japanese Lip Curves

[日本語](README.md) · [CI](https://github.com/khrtz/ja-lip-curves/actions/workflows/ci.yml) · [Releases](https://github.com/khrtz/ja-lip-curves/releases)

![Japanese phone intervals and the resulting VRM-vowel and rest curves.](docs/overview.png)

Convert Japanese phone intervals to normalized VRM vowel and rest curves. The JSON output can be edited independently of a particular model or remapped to a rig's morph target names.

## Getting started



Requires Python 3.10 or newer

```sh
python -m pip install https://github.com/khrtz/ja-lip-curves/releases/download/v0.1.1/ja_lip_curves-0.1.1-py3-none-any.whl
```

```sh
ja-lip-curves phones examples/ohayou.json curves.json
ja-lip-curves textgrid take.TextGrid curves.json --fps 60
```

For a long-format TextGrid with multiple phone tiers, pass `--tier`. Hard closures and silence stay closed, and short consonant intervals can bridge neighboring vowels. The [Godot import example](examples/godot_mouth.gd) maps channels to rig-specific blend shape names.

For sound plus a finalized transcript, add `spacy`, `sudachipy`, and `sudachidict-core` to a [Montreal Forced Aligner 3.x](https://montreal-forced-aligner.readthedocs.io/en/latest/user_guide/workflows/alignment.html) environment. Download the Japanese models and run the aligner in that environment:

MFA 3.4.5 ships a character-category definition for SudachiPy 0.6. If you see `NOOOVBOW2`, run `python -m pip install sudachipy==0.6.11 sudachidict-core==20260428` inside the MFA environment.

```sh
mfa model download acoustic japanese_mfa
mfa model download dictionary japanese_mfa
mfa model download g2p japanese_mfa
ja-lip-curves align take.wav take.txt curves.json
```

The bundled timing demo uses synthetic annotations.

## Demo and tests

```sh
python -m pip install -e ".[test]"
python examples/demo.py
python -m pytest
```

[MIT License](LICENSE)
