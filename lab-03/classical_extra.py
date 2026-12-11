import sys
from pathlib import Path

from PyQt5 import QtWidgets, uic

from classic import playfair, transposition, vigenere, rail_fence

FORM = Path(__file__).with_name("ui") / "classical_extra.ui"
ALGORITHMS = {
    "Vigenère": (vigenere, "ATTACKATDAWN", "LEMON"),
    "Rail Fence": (rail_fence, "WEAREDISCOVEREDFLEEATONCE", "3"),
    "Playfair": (playfair, "INSTRUMENTS", "MONARCHY"),
    "Transposition": (transposition, "ABCDEFGHIJ", "4"),
}


def main():
    app = QtWidgets.QApplication(sys.argv)
    page = uic.loadUi(str(FORM))
    page.resize(550, 400)

    def example(name):
        _, text, key = ALGORITHMS[name]
        page.plain.setPlainText(text)
        page.key.setText(key)
        page.cipher.clear()
        page.status.clear()

    def run(decrypt):
        cipher, _, _ = ALGORITHMS[page.algorithm.currentText()]
        source, target = (page.cipher, page.plain) if decrypt else (page.plain, page.cipher)
        try:
            text = source.toPlainText()
            if not text:
                raise ValueError("Nhập văn bản cần xử lý.")
            target.setPlainText(cipher(text, page.key.text(), decrypt))
        except ValueError as error:
            page.status.setText(str(error))
        else:
            page.status.setText("Giải mã thành công." if decrypt else "Mã hóa thành công.")

    page.algorithm.addItems(list(ALGORITHMS))
    page.algorithm.currentTextChanged.connect(example)
    example(page.algorithm.currentText())
    page.encrypt.clicked.connect(lambda: run(False))
    page.decrypt.clicked.connect(lambda: run(True))
    page.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
