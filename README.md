# Japanese Lip Curves

[English](README.en.md) · [CI](https://github.com/khrtz/ja-lip-curves/actions/workflows/ci.yml) · [Releases](https://github.com/khrtz/ja-lip-curves/releases)

![音素の区間から5母音と閉口のカーブを作ったタイミング図](docs/overview.png)

日本語の音素区間から VRM の `aa / ih / ou / ee / oh` と閉口の重みを作る Python ライブラリです。カーブを独立した JSON に保存し、口形の切り替わりをあとから調整したり、リグの名前に合わせて対応づけたりできます。

## 始め方



Python 3.10 以上

```sh
python -m pip install https://github.com/khrtz/ja-lip-curves/releases/download/v0.1.0/ja_lip_curves-0.1.0-py3-none-any.whl
```

```sh
ja-lip-curves phones examples/ohayou.json curves.json
ja-lip-curves textgrid take.TextGrid curves.json --fps 60
```

長形式 TextGrid で音素層が複数あるときは `--tier` で選びます。ハードな閉口と無音は保ち、短い子音は前後の母音につなぎます。[Godot 用の読み込み例](examples/godot_mouth.gd) は、対象の形状キー名を対応表で渡す方式です。

音声と確定台詞から始める場合は、日本語の辞書・音響モデル・G2P を入れた [Montreal Forced Aligner](https://montreal-forced-aligner.readthedocs.io/en/latest/user_guide/workflows/alignment.html) 環境で `ja-lip-curves align take.wav take.txt curves.json` を実行します。付属デモの音素時刻は合成した例です。

## デモとテスト

```sh
python -m pip install -e ".[test]"
python examples/demo.py
python -m pytest
```

[MIT License](LICENSE)
