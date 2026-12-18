import hashlib


def blake2(message):
    return hashlib.blake2b(message, digest_size=64).digest()


def main():
    text = input("Nhập chuỗi văn bản: ")
    print("Chuỗi văn bản đã nhập:", text)
    print("BLAKE2 Hash:", blake2(text.encode("utf-8")).hex())


if __name__ == "__main__":
    main()
