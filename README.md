# movable — KAIRO PRO 233（レトロPC 3Dモデル）

1997年ごろのベージュPCを、Blenderで作った可動式3Dモデルと、ブラウザで遊べる3Dビューアです。
ブランド名「KAIRO」「KAIRO/OS」はこのプロジェクト用に作ったオリジナルです。

![セット](previews/set.png)

## 中身

| フォルダ | 内容 |
|---|---|
| `blender/` | `retro_pc_tower.blend`・`retro_pc_monitor.blend`・`retro_pc_keyboard.blend`・`retro_pc_mouse.blend`・`retro_pc_set.blend`（全部入り＋ケーブル）。どれもタイムライン（1〜120フレーム）に動きのアニメーション入り |
| `blender/scripts/` | モデルを生成する Python スクリプト（`bpy` 5.2）。`python build.py` で .blend と GLB を作り直せます |
| `web/` | three.js の3Dビューア（`index.html`、ARモード入り）。GLB と、アーティファクト用に base64 化した `*.glb.txt` |
| `previews/` | Cycles でレンダリングしたプレビュー画像 |

## ビューアでできること

- セット／本体／モニター／キーボード／マウス／デスク表示、360°回転、ピンチ・ホイールで拡大縮小
- 本体の電源ボタンでCRTが点灯（ウォームアップ、走査線、ちらつき）→ BIOS → 起動画面 → ログイン
- キーを押すとログインしてホーム画面。メモ、おえかき、ミニゲームなど
- マウスをドラッグしてカーソル操作、左右ボタンでクリック
- CDトレイ、モニターの首振り・チルト、キーボードの脚が動く

## アプリとしてインストール（Chrome）

GitHub Pages 版を Chrome で開くと、右上に「インストール」ボタンが出ます（アドレスバーのインストールアイコンやメニューの「アプリをインストール」「ホーム画面に追加」でも可）。
インストールするとアプリとして単独のウィンドウで開き、一度開いたモデルやARのファイルはオフラインでも使えます。アイコンを長押しすると「ARモード」「デスク表示」のショートカットも出ます。

## ARモード（スマホ）

GitHub Pages 版で開きます：`https://raybbb101.github.io/Movable/web/#ar`（Pages を有効にしたあと）

1. 「ARをはじめる」→ カメラとモーションセンサーを許可
2. 机に向けて、輪の位置にPCを置く。画面のピンチ、カメラの前で両手の人差し指を広げる／狭める、またはスライダーで大きさを決めて **OK**
3. 指先をボタンやキーに重ねるとハイライト。**指を曲げて→伸ばす**（離したとき）に押したことになる
4. 手を**握る形**でマウスに重ねるとマウスをつかめる。そのまま動かすとカーソルが動き、人差し指を曲げ伸ばしで左クリック、中指で右クリック

指の検出は [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)（Apache-2.0、`web/lib/mediapipe/` に同梱）。
iPhone の Safari は WebXR に対応していないため、床や机の認識はしていません。スマホの傾きセンサーで向きだけを追う「簡易AR」なので、歩き回ると少しずれます。
アーティファクト版（claude.ai）の中ではカメラが使えないため、AR ボタンはこのページへの案内になります。

## ローカルで開く

```
cd web
python3 -m http.server 8000
# http://localhost:8000/ を開く
```
