# ComfyUIMover

![Tests](https://github.com/USERNAME/ComfyUIMover/workflows/Tests/badge.svg)

このリポジトリは、個人用途で作成したComfyUI出力ファイルの移動スクリプトです。

## 概要
- `move_comfyui_files.py` は、指定フォルダ内の `ComfyUI_数字_.png` ファイルを別フォルダへ移動します。
	- 移動先に同名ファイルがある場合、移動元ファイル名の拡張子直前に `_YYYYMMDD`（実行日付）を付与してリネームし、再度移動を試みます。
	- それでも同名ファイルが存在する場合はエラーとなり、移動されません。
	- 同名ファイルが存在する場合は、拡張子直前に _YYYYMMDDHHMM を付与してリネームします。
	- テストコードは `tests/` フォルダにあります。
	- このスクリプトは個人用の簡易ツールです。
- テストコードは `tests/` フォルダにあります。

## 使い方
```
python move_comfyui_files.py <ソースフォルダ> <移動先フォルダ>
```
例：
```
python move_comfyui_files.py C:\source C:\destination
```

## テスト
テストを実行するには、以下のコマンドを使用します：

```bash
# 依存関係をインストール
pip install -r requirements-dev.txt

# テストを実行
pytest tests/
```

GitHub Actionsにより、プッシュやプルリクエスト時に自動的にテストが実行されます。

## 注意
- このスクリプトは個人用の簡易ツールです。
- メンテナンスや機能追加の予定はありません。
- ご利用は自己責任でお願いします。
