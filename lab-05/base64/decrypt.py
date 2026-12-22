import base64
from pathlib import Path

DATA_FILE = Path(__file__).with_name("data.txt")


def decode_file(path=DATA_FILE):
    encoded = Path(path).read_text(encoding="ascii").strip()
    return base64.b64decode(encoded, validate=True).decode("utf-8")


def main():
    try:
        print("Chuỗi sau khi giải mã:", decode_file())
    except FileNotFoundError:
        raise SystemExit("Chưa có data.txt. Hãy chạy encrypt.py trước.")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Lỗi đọc dữ liệu Base64: {error}")


if __name__ == "__main__":
    main()
