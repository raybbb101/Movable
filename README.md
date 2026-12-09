# movable — KAIRO PRO 233（レトロPC 3Dモデル）

1997年ごろのベージュPCを、Blenderで作った可動式3Dモデルと、ブラウザで遊べる3Dビューアです。
ブランド名「KAIRO」「KAIRO/OS」はこのプロジェクト用に作ったオリジナルです。

![セット](previews/set.png)

## 中身

| フォルダ | 内容 |
|---|---|
| `blender/` | `retro_pc_tower.blend`・`retro_pc_monitor.blend`・`retro_pc_keyboard.blend`・`retro_pc_mouse.blend`・`retro_pc_set.blend`（全部入り＋ケーブル）。どれもタイムライン（1〜120フレーム）に動きのアニメーション入り |
| `blender/scripts/` | モデルを生成する Python スクリプト（`bpy` 5.2）。`python build.py` で .blend と GLB を作り直せます |
| `web/` | three.js の3Dビューア（`index.html`）。GLB と、アーティファクト用に base64 化した `*.glb.txt` |
| `previews/` | Cycles でレンダリングしたプレビュー画像 |

## ビューアでできること

- セット／本体／モニター／キーボード／マウス／デスク表示、360°回転、ピンチ・ホイールで拡大縮小
- 本体の電源ボタンでCRTが点灯（ウォームアップ、走査線、ちらつき）→ BIOS → 起動画面 → ログイン
- キーを押すとログインしてホーム画面。メモ、おえかき、ミニゲームなど
- マウスをドラッグしてカーソル操作、左右ボタンでクリック
- CDトレイ、モニターの首振り・チルト、キーボードの脚が動く

## ローカルで開く

```
cd web
python3 -m http.server 8000
# http://localhost:8000/ を開く
```
