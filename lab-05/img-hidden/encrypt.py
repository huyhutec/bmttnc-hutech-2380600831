"""Giấu văn bản UTF-8 trong các bit thấp nhất của ba kênh RGB."""
import argparse
from pathlib import Path

from PIL import Image

END = b"\xff\xfe"  # 1111111111111110, không xuất hiện trong UTF-8 hợp lệ.


def encode_image(image_path, message, output_path=None):
    source = Path(image_path)
    target = Path(output_path) if output_path else source.with_name("encoded_image.png")
    if source.resolve() == target.resolve():
        raise ValueError("Chọn tệp đầu ra khác ảnh gốc.")
    if target.suffix.lower() != ".png":
        raise ValueError("Hãy lưu ảnh kết quả dưới dạng PNG.")
    payload = message.encode("utf-8") + END
    with Image.open(source) as original:
        img = original.convert("RGBA" if "A" in original.getbands() else "RGB")
    capacity = (img.width * img.height * 3) // 8
    if len(payload) > capacity:
        raise ValueError(f"Ảnh quá nhỏ. Sức chứa tối đa {max(0, capacity - 2)} byte UTF-8.")
    pixels = img.load()
    for bit in range(len(payload) * 8):
        index, channel = divmod(bit, 3)
        row, col = divmod(index, img.width)
        pixel = list(pixels[col, row])
        value = (payload[bit // 8] >> (7 - bit % 8)) & 1
        pixel[channel] = (pixel[channel] & 0xFE) | value
        pixels[col, row] = tuple(pixel)
    img.save(target, format="PNG")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image_path", help="Ví dụ: image.jpg")
    parser.add_argument("message", help='Ví dụ: "Xin chào HUTECH"')
    args = parser.parse_args()
    try:
        print("Steganography complete. Encoded image saved as",
              encode_image(args.image_path, args.message))
    except (OSError, ValueError) as error:
        raise SystemExit(f"Lỗi: {error}")
