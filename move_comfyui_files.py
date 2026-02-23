from datetime import datetime
import os
import shutil
import glob
import re
import sys
from pathlib import Path

def move_comfyui_files(source_folder, destination_folder):
    def add_timestamp_to_filename(filepath):
        """
        ファイル名の拡張子直前に_YYYYMMDDを付与するだけ
        例: ComfyUI_1_.png → ComfyUI_1_.20260223.png
        """
        base = os.path.basename(filepath)
        name, ext = os.path.splitext(base)
        today = datetime.now().strftime("%Y%m%d%H%M")
        new_name = f"{name}_{today}{ext}"
        return os.path.join(os.path.dirname(filepath), new_name)

    """
    ComfyUI_数字_.png パターンにマッチするファイルを移動します

    Args:
        source_folder: 検索元のフォルダパス
        destination_folder: 移動先のフォルダパス
    """
    # 移動先フォルダが存在しない場合は作成
    os.makedirs(destination_folder, exist_ok=True)

    # ファイルパターンを検索（まずglobで候補を取得）
    pattern = os.path.join(source_folder, "ComfyUI_*_.png")
    all_files = glob.glob(pattern)

    # 正規表現で数字のみにフィルタリング
    regex_pattern = re.compile(r'ComfyUI_\d+_\.png$')
    matched_files = [f for f in all_files if regex_pattern.search(os.path.basename(f))]

    if not matched_files:
        print(f"マッチするファイルが見つかりませんでした")
        print(f"検索パターン: ComfyUI_数字_.png")
        print(f"検索フォルダ: {source_folder}")
        return

    print(f"{len(matched_files)} 個のファイルが見つかりました")

    # ファイルを移動
    moved_count = 0
    for file_path in matched_files:
        filename = os.path.basename(file_path)
        destination_path = os.path.join(destination_folder, filename)
        # 移動元と移動先が同じ場合は何もしない
        if os.path.abspath(file_path) == os.path.abspath(destination_path):
            print(f"エラー: {filename} の移動元と移動先が同じです。移動を中止します。")
            continue
        # 1回目: そのまま移動
        if not os.path.exists(destination_path):
            try:
                shutil.move(file_path, destination_path)
                print(f"移動完了: {filename}")
                moved_count += 1
            except Exception as e:
                print(f"エラー: {filename} の移動に失敗しました - {e}")
            continue
        # 2回目: タイムスタンプ付きでリネームして再移動
        ts_file_path = add_timestamp_to_filename(file_path)
        ts_filename = os.path.basename(ts_file_path)
        ts_destination_path = os.path.join(destination_folder, ts_filename)
        # まずリネーム後のファイルパスが存在しないことを確認
        if os.path.exists(ts_file_path):
            print(f"エラー: {ts_filename} というファイルが既に存在するため、リネームできません。移動を中止します。")
            continue
        if os.path.exists(ts_destination_path):
            print(f"エラー: {ts_filename} も既に存在します。移動を中止します。")
            continue
        try:
            os.rename(file_path, ts_file_path)
        except Exception as e:
            print(f"エラー: {filename} のリネームに失敗しました - {e}")
            continue
        try:
            shutil.move(ts_file_path, ts_destination_path)
            print(f"移動完了: {ts_filename}")
            moved_count += 1
        except Exception as e:
            print(f"エラー: {ts_filename} の移動に失敗しました - {e}")

    print(f"\n合計 {moved_count} 個のファイルを {source_folder} から {destination_folder}へ移動しました")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("使い方: python move_comfyui_files.py <ソースフォルダ> <移動先フォルダ>")
        print("例: python move_comfyui_files.py C:\\source C:\\destination")
        sys.exit(1)

    source_folder = sys.argv[1]
    destination_folder = sys.argv[2]

    if not os.path.exists(source_folder):
        print(f"エラー: ソースフォルダが存在しません: {source_folder}")
        sys.exit(1)

    move_comfyui_files(source_folder, destination_folder)
