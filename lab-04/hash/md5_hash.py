"""MD5 tự cài đặt. Dùng --theo-de để tái hiện phép tính ở trang 143–144."""
MASK = 0xFFFFFFFF
ROTATIONS = (
    (7, 12, 17, 22), (5, 9, 14, 20), (4, 11, 16, 23), (6, 10, 15, 21)
)
CONSTANTS = (
    0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee,
    0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501,
    0x698098d8, 0x8b44f7af, 0xffff5bb1, 0x895cd7be,
    0x6b901122, 0xfd987193, 0xa679438e, 0x49b40821,
    0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa,
    0xd62f105d, 0x02441453, 0xd8a1e681, 0xe7d3fbc8,
    0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed,
    0xa9e3e905, 0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a,
    0xfffa3942, 0x8771f681, 0x6d9d6122, 0xfde5380c,
    0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70,
    0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x04881d05,
    0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665,
    0xf4292244, 0x432aff97, 0xab9423a7, 0xfc93a039,
    0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1,
    0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1,
    0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391,
)


def left_rotate(value, shift):
    return ((value << shift) | (value >> (32 - shift))) & MASK


def md5(message, theo_de=False):
    a, b, c, d = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    # Chuẩn MD5 ghi độ dài theo bit. Ví dụ trong giáo trình ghi theo byte.
    length = len(message) if theo_de else len(message) * 8
    message = message + b"\x80"
    message += b"\x00" * ((56 - len(message)) % 64)
    message += (length % (1 << 64)).to_bytes(8, "little")

    for offset in range(0, len(message), 64):
        block = message[offset:offset + 64]
        words = [int.from_bytes(block[i:i + 4], "little") for i in range(0, 64, 4)]
        a0, b0, c0, d0 = a, b, c, d
        for j in range(64):
            if j < 16:
                f, g = (b & c) | (~b & d), j
            elif j < 32:
                f, g = (d & b) | (~d & c), (5 * j + 1) % 16
            elif j < 48:
                f, g = b ^ c ^ d, (3 * j + 5) % 16
            else:
                f, g = c ^ (b | ~d), (7 * j) % 16
            constant = 0x5A827999 if theo_de else CONSTANTS[j]
            shift = 3 if theo_de else ROTATIONS[j // 16][j % 4]
            value = (a + f + constant + words[g]) & MASK
            next_b = (b + left_rotate(value, shift)) & MASK
            a, b, c, d = d, next_b, b, c

        a, b = (a + a0) & MASK, (b + b0) & MASK
        c, d = (c + c0) & MASK, (d + d0) & MASK

    if theo_de:
        return f"{a:08x}{b:08x}{c:08x}{d:08x}"
    return b"".join(word.to_bytes(4, "little") for word in (a, b, c, d)).hex()


if __name__ == "__main__":
    import sys

    text = input("Nhập chuỗi cần băm: ")
    result = md5(text.encode("utf-8"), theo_de="--theo-de" in sys.argv)
    print(f"Mã băm MD5 của chuỗi '{text}' là: {result}")
