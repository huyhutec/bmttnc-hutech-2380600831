"""Mở rộng 01. Mở hai cửa sổ client và một server để trò chuyện."""
import sys
import threading

from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QVBoxLayout, QWidget,
)

from client import connect, disconnect, receive_messages
from server import encrypt_message, send_packet


class Receiver(QObject):
    connected = pyqtSignal()
    received = pyqtSignal(str)
    finished = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.sock = None
        self.key = None
        self.stopping = threading.Event()

    def run(self):
        reason = "Đã ngắt kết nối."
        try:
            self.sock, self.key = connect()
            if not self.stopping.is_set():
                self.connected.emit()
                receive_messages(self.sock, self.key, self.received.emit)
        except (EOFError, OSError, ValueError) as error:
            if not self.stopping.is_set():
                reason = f"Kiểm tra server localhost:12345 · {error}"
        finally:
            if self.sock is not None:
                disconnect(self.sock)
            self.finished.emit(reason)

    def send(self, message):
        send_packet(self.sock, encrypt_message(self.key, message))

    def stop(self):
        self.stopping.set()
        if self.sock is not None:
            disconnect(self.sock)


class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chat AES và RSA")
        self.resize(640, 460)
        self.receiver = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        layout.addWidget(QLabel("<h2>Trò chuyện · AES và RSA</h2>"))
        row = QHBoxLayout()
        self.status = QLabel("Khởi động server.py trước khi kết nối.")
        self.status.setWordWrap(True)
        self.toggle = QPushButton("Kết nối")
        self.toggle.clicked.connect(self.toggle_connection)
        row.addWidget(self.status, 1)
        row.addWidget(self.toggle)
        layout.addLayout(row)
        self.messages = QPlainTextEdit(readOnly=True)
        self.messages.setPlaceholderText("Tin nhắn sẽ xuất hiện ở đây.")
        layout.addWidget(self.messages)
        compose = QHBoxLayout()
        self.text = QLineEdit()
        self.text.setPlaceholderText("Nhập tin nhắn và nhấn Enter")
        self.text.returnPressed.connect(self.send)
        self.submit = QPushButton("Gửi")
        self.submit.clicked.connect(self.send)
        compose.addWidget(self.text)
        compose.addWidget(self.submit)
        layout.addLayout(compose)
        self.set_chat_enabled(False)

    def set_chat_enabled(self, enabled):
        self.text.setEnabled(enabled)
        self.submit.setEnabled(enabled)

    def toggle_connection(self):
        self.toggle.setEnabled(False)
        if self.receiver:
            self.set_chat_enabled(False)
            self.receiver.stop()
            return
        self.status.setText("Đang trao đổi khóa RSA…")
        self.receiver = Receiver()
        self.receiver.connected.connect(self.on_connected)
        self.receiver.received.connect(self.on_received)
        self.receiver.finished.connect(self.on_finished)
        threading.Thread(target=self.receiver.run, daemon=True).start()

    def on_connected(self):
        self.status.setText("Đã kết nối · localhost:12345")
        self.toggle.setText("Ngắt kết nối")
        self.toggle.setEnabled(True)
        self.set_chat_enabled(True)
        self.text.setFocus()

    def on_received(self, message):
        self.messages.appendPlainText(f"Nhận  ·  {message}")

    def on_finished(self, reason):
        self.receiver = None
        self.status.setText(reason)
        self.toggle.setText("Kết nối")
        self.toggle.setEnabled(True)
        self.set_chat_enabled(False)

    def send(self):
        message = self.text.text()
        if not message or not self.receiver:
            return
        try:
            self.receiver.send(message)
        except (OSError, ValueError) as error:
            self.status.setText(str(error))
            return
        self.messages.appendPlainText(f"Bạn  ·  {message}")
        self.text.clear()
        if message == "exit":
            self.toggle_connection()

    def closeEvent(self, event):
        if self.receiver:
            self.receiver.stop()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatWindow()
    window.show()
    sys.exit(app.exec_())
