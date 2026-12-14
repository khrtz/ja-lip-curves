# Japanese Lip Curves

[English](README.en.md) · [CI](https://github.com/khrtz/ja-lip-curves/actions/workflows/ci.yml) · [Releases](https://github.com/khrtz/ja-lip-curves/releases)

![音素の区間から5母音と閉口のカーブを作ったタイミング図](docs/overview.png)

日本語の音素区間から VRM の `aa / ih / ou / ee / oh` と閉口の重みを作る Python ライブラリです。カーブを独立した JSON に保存し、口形の切り替わりをあとから調整したり、リグの名前に合わせて対応づけたりできます。

## 始め方



Python 3.10 以上

```sh
python -m pip install https://github.com/khrtz/ja-lip-curves/releases/download/v0.1.1/ja_lip_curves-0.1.1-py3-none-any.whl
```

```sh
ja-lip-curves phones examples/ohayou.json curves.json
ja-lip-curves textgrid take.TextGrid curves.json --fps 60
```

長形式 TextGrid で音素層が複数あるときは `--tier` で選びます。ハードな閉口と無音は保ち、短い子音は前後の母音につなぎます。[Godot 用の読み込み例](examples/godot_mouth.gd) は、対象の形状キー名を対応表で渡す方式です。

音声と確定台詞から始める場合は [Montreal Forced Aligner 3.x](https://montreal-forced-aligner.readthedocs.io/en/latest/user_guide/workflows/alignment.html) の環境に `spacy`、`sudachipy`、`sudachidict-core` を追加します。日本語モデルを揃えてから次を実行してください。

MFA 3.4.5 に同梱される文字カテゴリ定義は SudachiPy 0.6 系を想定しています。`NOOOVBOW2` エラーが出る場合は、MFA 環境内で `python -m pip install sudachipy==0.6.11 sudachidict-core==20260428` を実行してください。

```sh
mfa model download acoustic japanese_mfa
mfa model download dictionary japanese_mfa
mfa model download g2p japanese_mfa
ja-lip-curves align take.wav take.txt curves.json
```

付属デモの音素時刻は合成した例です。

## デモとテスト

```sh
python -m pip install -e ".[test]"
python examples/demo.py
python -m pytest
```

[MIT License](LICENSE)
