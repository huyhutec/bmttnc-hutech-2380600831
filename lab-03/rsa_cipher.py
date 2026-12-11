import sys

from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

from http_client import call_api
from ui.rsa import Ui_MainWindow


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    def request(self, action, payload=None):
        try:
            return call_api("rsa", action, payload)
        except ValueError as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))
            return None

    def show_result(self, message):
        QMessageBox.information(self, self.windowTitle(), message)

    def call_api_gen_keys(self):
        data = self.request("generate_keys")
        if data is not None:
            self.show_result(data["message"])

    def call_api_encrypt(self):
        data = self.request("encrypt", {
            "message": self.ui.txt_plain_text.toPlainText(),
            "key_type": "public",
        })
        if data is not None:
            self.ui.txt_cipher_text.setPlainText(data["encrypted_message"])
            self.show_result("Encrypted Successfully")

    def call_api_decrypt(self):
        data = self.request("decrypt", {
            "ciphertext": self.ui.txt_cipher_text.toPlainText(),
            "key_type": "private",
        })
        if data is not None:
            self.ui.txt_plain_text.setPlainText(data["decrypted_message"])
            self.show_result("Decrypted Successfully")

    def call_api_sign(self):
        data = self.request("sign", {"message": self.ui.txt_info.toPlainText()})
        if data is not None:
            self.ui.txt_sign.setPlainText(data["signature"])
            self.show_result("Signed Successfully")

    def call_api_verify(self):
        data = self.request("verify", {
            "message": self.ui.txt_info.toPlainText(),
            "signature": self.ui.txt_sign.toPlainText(),
        })
        if data is not None:
            self.show_result("Verified Successfully" if data["is_verified"] else "Verified Fail")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
