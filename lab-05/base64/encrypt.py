"""Bài 5.5.1 – Biểu diễn chuỗi UTF-8 dưới dạng Base64."""
import base64
from pathlib import Path

DATA_FILE = Path(__file__).with_name("data.txt")


def encode_text(text, path=DATA_FILE):
    encoded = base64.b64encode(text.encode("utf-8")).decode("ascii")
    Path(path).write_text(encoded, encoding="ascii")
    return encoded


def main():
    text = input("Nhập thông tin cần mã hóa: ")
    try:
        encode_text(text)
        print("Đã mã hóa và ghi vào tệp data.txt")
    except OSError as error:
        raise SystemExit(f"Lỗi ghi tệp: {error}")


if __name__ == "__main__":
    main()
