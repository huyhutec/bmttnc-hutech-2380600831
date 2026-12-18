"""Mở rộng 02. Mô phỏng cả hai phía của phiên trao đổi DH."""
import sys

from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget,
)

from client import exchange
from server import PUBLIC_KEY_FILE, create_server_key


class KeyGenerator(QThread):
    ready = pyqtSignal(object)
    failed = pyqtSignal(str)

    def run(self):
        try:
            self.ready.emit(create_server_key())
        except (OSError, ValueError) as error:
            self.failed.emit(str(error))


class DHWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Trao đổi khóa Diffie–Hellman")
        self.resize(780, 590)
        self.server_private = None
        self.worker = KeyGenerator(self)
        self.worker.ready.connect(self.show_key)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.enable_buttons)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        layout.addWidget(QLabel("<h2>Diffie–Hellman · 2048 bit</h2>"))
        actions = QHBoxLayout()
        self.generate = QPushButton("Tạo cặp khóa server")
        self.calculate = QPushButton("Tính và so sánh bí mật chung")
        self.calculate.setEnabled(False)
        self.generate.clicked.connect(self.start_generation)
        self.calculate.clicked.connect(self.compare)
        actions.addWidget(self.generate)
        actions.addWidget(self.calculate)
        layout.addLayout(actions)
        layout.addWidget(QLabel("Khóa công khai của server · server_public_key.pem"))
        self.pem = QPlainTextEdit(readOnly=True)
        layout.addWidget(self.pem)
        row = QHBoxLayout()
        self.client_value = self.secret_box(row, "Shared Secret · Client")
        self.server_value = self.secret_box(row, "Shared Secret · Server")
        layout.addLayout(row)
        self.status = QLabel("Tạo khóa server để bắt đầu.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

    def secret_box(self, row, title):
        column = QVBoxLayout()
        column.addWidget(QLabel(title))
        output = QPlainTextEdit(readOnly=True)
        column.addWidget(output)
        row.addLayout(column)
        return output

    def start_generation(self):
        self.generate.setEnabled(False)
        self.calculate.setEnabled(False)
        self.server_private = None
        for box in (self.pem, self.client_value, self.server_value):
            box.clear()
        self.status.setText("Đang sinh tham số DH 2048 bit. Có thể cần vài phút.")
        self.worker.start()

    def enable_buttons(self):
        self.generate.setEnabled(True)
        self.calculate.setEnabled(self.server_private is not None)

    def show_key(self, private_key):
        try:
            self.pem.setPlainText(PUBLIC_KEY_FILE.read_text(encoding="ascii"))
        except OSError as error:
            self.show_error(str(error))
            return
        self.server_private = private_key
        self.status.setText("Đã lưu khóa công khai. Bấm tính để trao đổi khóa với client.")

    def show_error(self, reason):
        self.status.setText(f"Lỗi tạo khóa · {reason}")

    def compare(self):
        self.client_value.clear()
        self.server_value.clear()
        try:
            client_public, client_secret = exchange()
            server_secret = self.server_private.exchange(client_public)
        except (OSError, ValueError) as error:
            self.status.setText(f"Hãy tạo lại khóa server. {error}")
            return
        self.client_value.setPlainText(client_secret.hex())
        self.server_value.setPlainText(server_secret.hex())
        if client_secret == server_secret:
            self.status.setText("Hai bên tính được cùng một bí mật.")
        else:
            self.status.setText("Hai kết quả khác nhau. Hãy tạo lại khóa server.")

    def closeEvent(self, event):
        if self.worker.isRunning():
            self.status.setText("Hãy chờ tạo khóa xong trước khi đóng cửa sổ.")
            event.ignore()
        else:
            event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DHWindow()
    window.show()
    sys.exit(app.exec_())
