from PIL import Image

def resize_with_padding(input_path, output_path, target_width=400, target_height=300):
    """
    画像に余白を追加してから縮小し、指定したサイズに調整する
    背景は透明、画像は中央配置
    
    Args:
        input_path: 入力画像のパス
        output_path: 出力画像のパス（.pngで保存推奨）
        target_width: 目標幅 (デフォルト: 400)
        target_height: 目標高さ (デフォルト: 300)
    """
    # 元の画像を開く
    original_img = Image.open(input_path)
    original_width, original_height = original_img.size
    
    print(f"元の画像サイズ: {original_width} x {original_height}")
    
    # 目標のアスペクト比を計算
    target_ratio = target_width / target_height
    original_ratio = original_width / original_height
    
    print(f"目標アスペクト比: {target_ratio:.3f}")
    print(f"元のアスペクト比: {original_ratio:.3f}")
    
    # アスペクト比に合わせて余白を追加するサイズを計算
    if original_ratio > target_ratio:
        # 元の画像の方が横長 → 上下に余白を追加
        padding_width = original_width
        padding_height = int(original_width / target_ratio)
    else:
        # 元の画像の方が縦長 → 左右に余白を追加
        padding_height = original_height
        padding_width = int(original_height * target_ratio)
    
    print(f"余白追加後のサイズ: {padding_width} x {padding_height}")
    
    # 透明な背景で新しいキャンバスを作成
    padded_img = Image.new('RGBA', (padding_width, padding_height), (0, 0, 0, 0))
    
    # 元の画像を中央に配置するための位置を計算
    x_offset = (padding_width - original_width) // 2
    y_offset = (padding_height - original_height) // 2
    
    print(f"画像の配置位置: x={x_offset}, y={y_offset}")
    
    # 元の画像がRGBAでない場合は変換
    if original_img.mode != 'RGBA':
        original_img = original_img.convert('RGBA')
    
    # 元の画像を新しいキャンバスに貼り付け
    padded_img.paste(original_img, (x_offset, y_offset), original_img)
    
    # 目標サイズにリサイズ（高品質なリサンプリング）
    final_img = padded_img.resize((target_width, target_height), Image.Resampling.LANCZOS)
    
    # 画像を保存（PNGで保存して透明度を保持）
    final_img.save(output_path, 'PNG')
    print(f"最終画像を保存しました: {output_path}")
    print(f"最終画像サイズ: {target_width} x {target_height}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("使用方法: python script.py <input_file> <output_file>")
        print("例: python script.py input.jpg output.png")
    else:
        input_file = sys.argv[1]
        output_file = sys.argv[2]
        resize_with_padding(input_file, output_file)
