
#!/usr/bin/env python3
"""
PNG画像を正方形に変換するスクリプト
uvで仮想環境を使用
"""

from PIL import Image
import os
import sys
from pathlib import Path

def make_square_with_padding(input_path, output_path=None, bg_color=(0, 0, 0, 0), position='center'):
    """
    横長画像を正方形にする関数
    
    Args:
        input_path (str): 入力画像のパス
        output_path (str): 出力画像のパス（Noneの場合は自動生成）
        bg_color (tuple): 背景色 (R, G, B, A) デフォルトは透明
        position (str): 画像の配置位置 ('center', 'top', 'bottom', 'left', 'right')
    """
    try:
        # パスをPathオブジェクトに変換
        input_path = Path(input_path)
        
        if not input_path.exists():
            print(f"エラー: ファイル '{input_path}' が見つかりません")
            return None
        
        # 画像を開く
        img = Image.open(input_path)
        width, height = img.size
        
        print(f"元画像: {input_path.name}")
        print(f"サイズ: {width} x {height}")
        
        # すでに正方形の場合
        if width == height:
            print("画像はすでに正方形です")
            if output_path:
                img.save(output_path)
                print(f"コピー保存: {output_path}")
            return img
        
        # 正方形のサイズを決定（長い辺に合わせる）
        square_size = max(width, height)
        print(f"正方形サイズ: {square_size} x {square_size}")
        
        # 新しい正方形キャンバスを作成
        new_img = Image.new('RGBA', (square_size, square_size), bg_color)
        
        # 配置位置を計算
        if position == 'center':
            x = (square_size - width) // 2
            y = (square_size - height) // 2
        elif position == 'top':
            x = (square_size - width) // 2
            y = 0
        elif position == 'bottom':
            x = (square_size - width) // 2
            y = square_size - height
        elif position == 'left':
            x = 0
            y = (square_size - height) // 2
        elif position == 'right':
            x = square_size - width
            y = (square_size - height) // 2
        else:
            x = (square_size - width) // 2
            y = (square_size - height) // 2
        
        # 元画像を指定位置に配置
        new_img.paste(img, (x, y))
        
        # 出力パスが指定されていない場合は自動生成
        if output_path is None:
            output_path = input_path.parent / f"{input_path.stem}_square{input_path.suffix}"
        
        # 保存
        new_img.save(output_path)
        print(f"✅ 正方形画像を保存: {output_path}")
        
        return new_img
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return None

def batch_convert(folder_path, output_folder=None, bg_color=(0, 0, 0, 0), position='center'):
    """フォルダ内のPNG画像を一括変換"""
    folder_path = Path(folder_path)
    
    if not folder_path.exists():
        print(f"エラー: フォルダ '{folder_path}' が見つかりません")
        return
    
    if output_folder:
        output_folder = Path(output_folder)
        output_folder.mkdir(exist_ok=True)
    
    png_files = list(folder_path.glob("*.png"))
    
    if not png_files:
        print("PNG ファイルが見つかりませんでした")
        return
    
    print(f"\n{len(png_files)} 個のPNGファイルを処理します...")
    
    for png_file in png_files:
        print(f"\n--- {png_file.name} ---")
        
        if output_folder:
            output_path = output_folder / png_file.name
        else:
            output_path = None
        
        make_square_with_padding(png_file, output_path, bg_color, position)

def main():
    """コマンドライン実行用のメイン関数"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  単一ファイル変換: uv run square_converter.py input.png [output.png]")
        print("  フォルダ一括変換: uv run square_converter.py folder_path [output_folder]")
        print("\nオプション例:")
        print("  - 透明背景（デフォルト）")
        print("  - 白背景: --bg white")
        print("  - 黒背景: --bg black")
        print("  - 配置: --position top|bottom|left|right|center")
        return
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 背景色とポジションの設定（簡単な例）
    bg_color = (0, 0, 0, 0)  # 透明
    position = 'center'
    
    # コマンドライン引数の簡単な解析
    if '--bg' in sys.argv:
        bg_index = sys.argv.index('--bg') + 1
        if bg_index < len(sys.argv):
            bg_option = sys.argv[bg_index]
            if bg_option == 'white':
                bg_color = (255, 255, 255, 255)
            elif bg_option == 'black':
                bg_color = (0, 0, 0, 255)
    
    if '--position' in sys.argv:
        pos_index = sys.argv.index('--position') + 1
        if pos_index < len(sys.argv):
            position = sys.argv[pos_index]
    
    # ファイルかフォルダかを判定
    path = Path(input_path)
    
    if path.is_file():
        print("単一ファイルを変換します")
        make_square_with_padding(input_path, output_path, bg_color, position)
    elif path.is_dir():
        print("フォルダ内のファイルを一括変換します")
        batch_convert(input_path, output_path, bg_color, position)
    else:
        print(f"エラー: '{input_path}' は有効なファイルまたはフォルダではありません")

if __name__ == "__main__":
    main()
