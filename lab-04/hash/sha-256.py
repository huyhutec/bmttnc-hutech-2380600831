import hashlib


def calculate_sha256_hash(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    data = input("Nhập dữ liệu để hash bằng SHA-256: ")
    print("Giá trị hash SHA-256:", calculate_sha256_hash(data))
