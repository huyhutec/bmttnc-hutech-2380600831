import sys

from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

from http_client import call_api
from ui.caesar import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)

    def call_api_encrypt(self):
        self.run_cipher("encrypt", self.ui.txt_plain_text, self.ui.txt_cipher_text)

    def call_api_decrypt(self):
        self.run_cipher("decrypt", self.ui.txt_cipher_text, self.ui.txt_plain_text)

    def run_cipher(self, action, source, target):
        try:
            text = source.toPlainText()
            if not (text.isascii() and text.isalpha()):
                raise ValueError("Enter letters A–Z for this Lab 2 Caesar implementation.")
            key = int(self.ui.txt_key.text())
            field = "plain_text" if action == "encrypt" else "cipher_text"
            result = call_api("caesar", action, {field: text, "key": key})
            target.setPlainText(result[f"{action}ed_message"])
        except (KeyError, ValueError) as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))
            return
        QMessageBox.information(self, self.windowTitle(), f"{action.capitalize()}ed Successfully")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
