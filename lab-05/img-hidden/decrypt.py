"""Đọc các bit RGB theo đúng thứ tự đã dùng khi giấu tin."""
import argparse

from PIL import Image

END = b"\xff\xfe"


def decode_image(encoded_image_path):
    data = bytearray()
    value = count = 0
    with Image.open(encoded_image_path) as original:
        img = original.convert("RGB")
        for channel in img.tobytes():
            value = (value << 1) | (channel & 1)
            count += 1
            if count == 8:
                data.append(value)
                value = count = 0
                if data.endswith(END):
                    try:
                        return data[:-len(END)].decode("utf-8")
                    except UnicodeDecodeError:
                        break
    raise ValueError("Không tìm thấy thông điệp UTF-8 hợp lệ trong ảnh.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("encoded_image_path", help="Ví dụ: encoded_image.png")
    args = parser.parse_args()
    try:
        print("Decoded message:", decode_image(args.encoded_image_path))
    except (OSError, ValueError) as error:
        raise SystemExit(f"Lỗi: {error}")
