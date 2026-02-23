import os
import shutil
import tempfile
import pytest
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from move_comfyui_files import move_comfyui_files

def create_test_files(folder, filenames):
    for name in filenames:
        with open(os.path.join(folder, name), 'w') as f:
            f.write('test')

def test_move_comfyui_files():
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        # テスト用ファイル名
        valid_files = [f'ComfyUI_{i}_.png' for i in range(3)]
        invalid_files = ['ComfyUI_test_.png', 'ComfyUI_123.txt', 'random.png']
        create_test_files(src, valid_files + invalid_files)

        move_comfyui_files(src, dst)

        # 有効ファイルは移動されているか
        for name in valid_files:
            assert not os.path.exists(os.path.join(src, name))
            assert os.path.exists(os.path.join(dst, name))
        # 無効ファイルは移動されていないか
        for name in invalid_files:
            assert os.path.exists(os.path.join(src, name))
            assert not os.path.exists(os.path.join(dst, name))

# 1. 移動先に同名ファイルが既に存在する場合
def test_move_with_existing_file():
    from datetime import datetime
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        fname = 'ComfyUI_1_.png'
        create_test_files(src, [fname])
        create_test_files(dst, [fname])  # 既に存在
        move_comfyui_files(src, dst)
        # タイムスタンプ付きファイルが移動されているか
        today = datetime.now().strftime("%Y%m%d%H%M")
        ts_fname = f"ComfyUI_1__{today}.png"
        assert not os.path.exists(os.path.join(src, fname))
        assert os.path.exists(os.path.join(dst, fname))
        assert os.path.exists(os.path.join(dst, ts_fname))

def test_move_with_existing_file_and_timestamped():
    """
    タイムスタンプ付きでも同名が存在する場合はエラーとなり、移動元ファイルはリネームされるが移動されない
    """
    from datetime import datetime
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        fname = 'ComfyUI_2_.png'
        create_test_files(src, [fname])
        today = datetime.now().strftime("%Y%m%d%H%M")
        ts_fname = f"ComfyUI_2__{today}.png"
        create_test_files(dst, [fname, ts_fname])  # どちらも既に存在
        move_comfyui_files(src, dst)
        # srcには元ファイルが残る（リネームも移動もされない）
        assert os.path.exists(os.path.join(src, fname))
        assert not os.path.exists(os.path.join(src, ts_fname))
        assert os.path.exists(os.path.join(dst, fname))
        assert os.path.exists(os.path.join(dst, ts_fname))

# 2. 空ディレクトリ（移動対象ファイルが0件）の場合
def test_move_empty_dir():
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        move_comfyui_files(src, dst)  # 何も起きない
        assert os.listdir(src) == []
        assert os.listdir(dst) == []

# 3. 例外発生時（パーミッションエラーを模擬）
import builtins
import types
def test_move_permission_error(monkeypatch):
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        fname = 'ComfyUI_2_.png'
        create_test_files(src, [fname])
        # shutil.moveを強制的に例外発生させる
        def raise_error(*a, **kw):
            raise PermissionError('mock')
        monkeypatch.setattr(shutil, 'move', raise_error)
        move_comfyui_files(src, dst)
        # ファイルは移動されていない
        assert os.path.exists(os.path.join(src, fname))
        assert not os.path.exists(os.path.join(dst, fname))

# 4. 移動元・移動先が同じパスの場合
def test_move_same_path():
    with tempfile.TemporaryDirectory() as src:
        fname = 'ComfyUI_3_.png'
        create_test_files(src, [fname])
        move_comfyui_files(src, src)
        # ファイルは消えずに残る（移動されない）
        assert os.path.exists(os.path.join(src, fname))

# 5. サブディレクトリ内のファイルは対象外
def test_move_subdir_ignored():
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        subdir = os.path.join(src, 'sub')
        os.makedirs(subdir)
        fname = 'ComfyUI_4_.png'
        create_test_files(subdir, [fname])
        move_comfyui_files(src, dst)
        # サブディレクトリのファイルは移動されない
        assert os.path.exists(os.path.join(subdir, fname))
        assert not os.path.exists(os.path.join(dst, fname))

# 6. 境界値（0や大きな値）
def test_move_boundary_values():
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        files = ['ComfyUI_0_.png', 'ComfyUI_999999_.png']
        create_test_files(src, files)
        move_comfyui_files(src, dst)
        for fname in files:
            assert not os.path.exists(os.path.join(src, fname))
            assert os.path.exists(os.path.join(dst, fname))

# 7. 大文字小文字の違い（OS依存）
def test_move_case_sensitive():
    with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
        files = ['ComfyUI_5_.PNG', 'comfyui_6_.png']
        create_test_files(src, files)
        move_comfyui_files(src, dst)
        # どちらも移動されない（拡張子や先頭が違うため）
        for fname in files:
            assert os.path.exists(os.path.join(src, fname))
            assert not os.path.exists(os.path.join(dst, fname))

if __name__ == "__main__":
    pytest.main([__file__])
