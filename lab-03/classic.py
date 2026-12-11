from string import ascii_uppercase


def letters(value):
    compact = "".join(value.split())
    if not compact or not compact.isascii() or not compact.isalpha():
        raise ValueError("Playfair dùng chữ A–Z và khoảng trắng.")
    return compact.upper().replace("J", "I")


def playfair(text, key, decrypt=False):
    square = "".join(dict.fromkeys(letters(key) + ascii_uppercase.replace("J", "")))
    message = letters(text)
    if decrypt and len(message) % 2:
        raise ValueError("Bản mã Playfair phải có số chữ chẵn.")
    result = []
    index = 0
    shift = -1 if decrypt else 1
    while index < len(message):
        a = message[index]
        b = message[index + 1:index + 2]
        if not decrypt and (not b or a == b):
            b = "Q" if a == "X" else "X"
            index += 1
        else:
            index += 2
        row, col = divmod(square.index(a), 5)
        row2, col2 = divmod(square.index(b), 5)
        if row == row2:
            col, col2 = (col + shift) % 5, (col2 + shift) % 5
        elif col == col2:
            row, row2 = (row + shift) % 5, (row2 + shift) % 5
        else:
            col, col2 = col2, col
        result.extend((square[row * 5 + col], square[row2 * 5 + col2]))
    return "".join(result)


def transposition(text, key, decrypt=False):
    columns = int(key)
    if columns < 1:
        raise ValueError("Số cột phải lớn hơn 0.")
    columns = min(columns, len(text))
    if not columns:
        return ""
    if not decrypt:
        return "".join(text[col::columns] for col in range(columns))
    rows, extra = divmod(len(text), columns)
    plain = list(text)
    offset = 0
    for col in range(columns):
        size = rows + (col < extra)
        plain[col::columns] = text[offset:offset + size]
        offset += size
    return "".join(plain)


def vigenere(text, key, decrypt=False):
    key = key.strip()
    if not (key.isascii() and key.isalpha()):
        raise ValueError("Use letters A-Z for the Vigenere key.")
    shifts = [ord(letter) - ord("A") for letter in key.upper()]
    result = []
    index = 0
    direction = -1 if decrypt else 1
    for letter in text:
        if letter.isascii() and letter.isalpha():
            base = ord("A" if letter.isupper() else "a")
            shift = direction * shifts[index % len(shifts)]
            result.append(chr(base + (ord(letter) - base + shift) % 26))
            index += 1
        else:
            result.append(letter)
    return "".join(result)


def rail_fence(text, key, decrypt=False):
    rails = int(key)
    if rails < 2:
        raise ValueError("Rail Fence requires at least two rails.")
    if rails >= len(text):
        return text
    period = 2 * (rails - 1)
    order = sorted(range(len(text)), key=lambda i: min(i % period, period - i % period))
    if not decrypt:
        return "".join(text[i] for i in order)
    result = [""] * len(text)
    for index, letter in zip(order, text):
        result[index] = letter
    return "".join(result)
