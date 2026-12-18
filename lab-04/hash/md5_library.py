import hashlib


def calculate_md5(input_string):
    return hashlib.md5(input_string.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    text = input("Nhập chuỗi cần băm: ")
    print(f"Mã băm MD5 của chuỗi '{text}' là: {calculate_md5(text)}")
