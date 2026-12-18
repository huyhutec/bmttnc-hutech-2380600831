from Crypto.Hash import SHA3_256


def sha3(message):
    return SHA3_256.new(data=message).digest()


def main():
    text = input("Nhập chuỗi văn bản: ")
    print("Chuỗi văn bản đã nhập:", text)
    print("SHA-3 Hash:", sha3(text.encode("utf-8")).hex())


if __name__ == "__main__":
    main()
