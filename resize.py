#!/usr/bin/env python3
"""
正方形画像を64x64と256x256にリサイズするスクリプト
uvで仮想環境を使用
"""

from PIL import Image, ImageFilter
import os
import sys
from pathlib import Path

def resize_image(input_path, size, output_path=None, quality='high', sharpen=False):
    """
    画像をリサイズする関数
    
    Args:
        input_path (str): 入力画像のパス
        size (int): リサイズ後のサイズ（正方形なので1つの値）
        output_path (str): 出力パス（Noneの場合は自動生成）
        quality (str): リサイズ品質 ('high', 'medium', 'low')
        sharpen (bool): リサイズ後にシャープネスを適用するか
    """
    try:
        input_path = Path(input_path)
        
        if not input_path.exists():
            print(f"エラー: ファイル '{input_path}' が見つかりません")
            return None
        
        # 画像を開く
        img = Image.open(input_path)
        original_size = img.size
        
        print(f"元画像: {input_path.name}")
        print(f"元サイズ: {original_size[0]} x {original_size[1]}")
        
        # 正方形でない場合は警告
        if original_size[0] != original_size[1]:
            print(f"⚠️  警告: 画像が正方形ではありません ({original_size[0]}x{original_size[1]})")
        
        # リサンプリング方法を品質に応じて選択
        if quality == 'high':
            resample = Image.LANCZOS  # 高品質、処理時間長い
        elif quality == 'medium':
            resample = Image.BILINEAR  # 中品質
        else:
            resample = Image.NEAREST  # 低品質、処理時間短い
        
        # リサイズ実行
        resized_img = img.resize((size, size), resample)
        
        # シャープネスを適用（小さいサイズの場合に有効）
        if sharpen and size <= 128:
            resized_img = resized_img.filter(ImageFilter.SHARPEN)
        
        # 出力パスの生成
        if output_path is None:
            suffix = f"_{size}x{size}"
            output_path = input_path.parent / f"{input_path.stem}{suffix}{input_path.suffix}"
        
        # 保存
        resized_img.save(output_path, optimize=True)
        print(f"✅ {size}x{size} にリサイズ完了: {output_path}")
        
        return resized_img
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return None

def create_multiple_sizes(input_path, sizes=[64, 256], output_folder=None, quality='high', sharpen=True):
    """
    1つの画像から複数サイズを生成
    
    Args:
        input_path (str): 入力画像のパス
        sizes (list): リサイズするサイズのリスト
        output_folder (str): 出力フォルダ（Noneの場合は元画像と同じフォルダ）
        quality (str): リサイズ品質
        sharpen (bool): 小サイズ時のシャープネス適用
    """
    input_path = Path(input_path)
    
    if output_folder:
        output_folder = Path(output_folder)
        output_folder.mkdir(parents=True, exist_ok=True)
    else:
        output_folder = input_path.parent
    
    print(f"\n--- {input_path.name} の複数サイズ生成 ---")
    
    results = {}
    for size in sizes:
        output_path = output_folder / f"{input_path.stem}_{size}x{size}{input_path.suffix}"
        
        # シャープネスは64x64以下の場合のみ適用
        apply_sharpen = sharpen and size <= 64
        
        result = resize_image(input_path, size, output_path, quality, apply_sharpen)
        results[size] = result
    
    return results

def batch_resize(input_folder, sizes=[64, 256], output_folder=None, quality='high'):
    """
    フォルダ内の画像を一括リサイズ
    
    Args:
        input_folder (str): 入力フォルダ
        sizes (list): リサイズするサイズのリスト
        output_folder (str): 出力フォルダ
        quality (str): リサイズ品質
    """
    input_folder = Path(input_folder)
    
    if not input_folder.exists():
        print(f"エラー: フォルダ '{input_folder}' が見つかりません")
        return
    
    # PNG画像を取得
    png_files = list(input_folder.glob("*.png"))
    
    if not png_files:
        print("PNG ファイルが見つかりませんでした")
        return
    
    print(f"\n📁 {len(png_files)} 個のPNGファイルを処理します...")
    print(f"📏 生成サイズ: {', '.join([f'{s}x{s}' for s in sizes])}")
    
    for png_file in png_files:
        create_multiple_sizes(png_file, sizes, output_folder, quality)

def create_icon_set(input_path, output_folder=None):
    """
    アイコン用の標準サイズセットを生成
    """
    # 一般的なアイコンサイズ
    icon_sizes = [16, 32, 48, 64, 96, 128, 256, 512]
    
    input_path = Path(input_path)
    
    if output_folder:
        output_folder = Path(output_folder)
    else:
        output_folder = input_path.parent / f"{input_path.stem}_icons"
    
    output_folder.mkdir(parents=True, exist_ok=True)
    
    print(f"\n🎯 アイコンセット生成: {input_path.name}")
    print(f"📁 出力フォルダ: {output_folder}")
    
    for size in icon_sizes:
        output_path = output_folder / f"icon_{size}x{size}.png"
        # 小さいサイズではシャープネスを適用
        sharpen = size <= 64
        resize_image(input_path, size, output_path, 'high', sharpen)
    
    print(f"✅ アイコンセット生成完了!")

def main():
    """コマンドライン実行用のメイン関数"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  基本リサイズ: uv run resize_square_images.py input.png")
        print("  サイズ指定: uv run resize_square_images.py input.png --sizes 64,128,256")
        print("  フォルダ一括: uv run resize_square_images.py folder_path/")
        print("  アイコンセット: uv run resize_square_images.py input.png --icons")
        print("  出力フォルダ指定: uv run resize_square_images.py input.png --output output_folder/")
        print("\nオプション:")
        print("  --sizes: カンマ区切りでサイズ指定 (デフォルト: 64,256)")
        print("  --quality: high|medium|low (デフォルト: high)")
        print("  --icons: 標準アイコンサイズセット生成")
        print("  --no-sharpen: シャープネス無効")
        return
    
    input_path = sys.argv[1]
    
    # デフォルト設定
    sizes = [64, 256]
    output_folder = None
    quality = 'high'
    sharpen = True
    create_icons = False
    
    # コマンドライン引数の解析
    if '--sizes' in sys.argv:
        sizes_index = sys.argv.index('--sizes') + 1
        if sizes_index < len(sys.argv):
            try:
                sizes = [int(s.strip()) for s in sys.argv[sizes_index].split(',')]
            except ValueError:
                print("エラー: サイズは数値で指定してください（例: 64,128,256）")
                return
    
    if '--output' in sys.argv:
        output_index = sys.argv.index('--output') + 1
        if output_index < len(sys.argv):
            output_folder = sys.argv[output_index]
    
    if '--quality' in sys.argv:
        quality_index = sys.argv.index('--quality') + 1
        if quality_index < len(sys.argv):
            quality = sys.argv[quality_index]
    
    if '--no-sharpen' in sys.argv:
        sharpen = False
    
    if '--icons' in sys.argv:
        create_icons = True
    
    # 処理実行
    path = Path(input_path)
    
    if path.is_file():
        if create_icons:
            create_icon_set(input_path, output_folder)
        else:
            print(f"📏 サイズ: {', '.join([f'{s}x{s}' for s in sizes])}")
            print(f"🎨 品質: {quality}")
            create_multiple_sizes(input_path, sizes, output_folder, quality, sharpen)
    elif path.is_dir():
        if create_icons:
            print("フォルダに対してアイコンセット生成はサポートされていません")
            return
        print(f"📁 フォルダ一括リサイズ")
        print(f"📏 サイズ: {', '.join([f'{s}x{s}' for s in sizes])}")
        print(f"🎨 品質: {quality}")
        batch_resize(input_path, sizes, output_folder, quality)
    else:
        print(f"エラー: '{input_path}' は有効なファイルまたはフォルダではありません")

if __name__ == "__main__":
    main()
