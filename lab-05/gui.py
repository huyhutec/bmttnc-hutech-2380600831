"""Câu mở rộng 01. Một cửa sổ với bốn bài thực hành độc lập."""
import importlib.util
import sys
from pathlib import Path

from PyQt5.QtCore import Qt, QProcess, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QPlainTextEdit, QPushButton, QTabWidget, QVBoxLayout, QWidget,
)

ROOT = Path(__file__).resolve().parent


def load(name, relative):
    # Hai thư mục đều có encrypt.py và decrypt.py. Nạp theo đường dẫn riêng.
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


b64 = load("b64_in", "base64/encrypt.py")
unb64 = load("b64_out", "base64/decrypt.py")
steg = load("image_in", "img-hidden/encrypt.py")
unsteg = load("image_out", "img-hidden/decrypt.py")
chat = load("chat", "ssl/client.py")
sys.path.insert(0, str(ROOT / "blockchain"))
from test_blockchain import Blockchain, demo, describe


def button(title, slot, secondary=False):
    control = QPushButton(title)
    control.setProperty("secondary", secondary)
    control.clicked.connect(slot)
    return control


def row(*widgets):
    layout = QHBoxLayout()
    for item in widgets:
        layout.addWidget(item)
    return layout


def output():
    return QPlainTextEdit(readOnly=True)


class Page(QWidget):
    def __init__(self, title, note):
        super().__init__()
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(22, 18, 22, 18)
        self.box.setSpacing(12)
        heading = QLabel(title)
        heading.setObjectName("heading")
        self.box.addWidget(heading)
        self.status = QLabel(note)
        self.status.setWordWrap(True)
        self.box.addWidget(self.status)

    def report(self, message, error=False):
        self.status.setStyleSheet("color: #a72f26;" if error else "color: #146858;")
        self.status.setText(message)


class Base64Page(Page):
    def __init__(self):
        super().__init__("Chuyển đổi Base64", "Dữ liệu được lưu tại base64/data.txt.")
        self.source = QPlainTextEdit()
        self.source.setPlaceholderText("Nhập văn bản, ví dụ hutech university")
        self.box.addWidget(self.source)
        self.box.addLayout(row(button("Mã hóa và lưu", self.encode),
                               button("Giải mã từ data.txt", self.decode, True)))
        self.encoded = output()
        self.decoded = output()
        self.box.addWidget(QLabel("Chuỗi Base64"))
        self.box.addWidget(self.encoded)
        self.box.addWidget(QLabel("Văn bản khôi phục"))
        self.box.addWidget(self.decoded)

    def encode(self):
        try:
            self.encoded.setPlainText(b64.encode_text(self.source.toPlainText()))
            self.decoded.clear()
            self.report("Đã ghi data.txt. Nhấn Giải mã để đọc lại tệp.")
        except OSError as error:
            self.report(str(error), True)

    def decode(self):
        try:
            self.encoded.setPlainText(b64.DATA_FILE.read_text(encoding="ascii"))
            self.decoded.setPlainText(unb64.decode_file())
            self.report("Đã đọc và giải mã data.txt.")
        except (ValueError, OSError) as error:
            self.decoded.clear()
            self.report(f"Kiểm tra data.txt hoặc mã hóa lại. {error}", True)


class Listener(QThread):
    ready = pyqtSignal(str)
    received = pyqtSignal(str)
    problem = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.conn = None

    def run(self):
        try:
            self.conn = chat.connect()
            if not self.isInterruptionRequested():
                self.ready.emit(self.conn.version())
                chat.receive_data(self.conn, self.received.emit)
        except (ValueError, OSError) as error:
            if not self.isInterruptionRequested():
                self.problem.emit(f"Kiểm tra server và chứng chỉ. {error}")
        finally:
            if self.conn:
                chat.disconnect(self.conn)

    def stop(self):
        self.requestInterruption()
        if self.conn:
            chat.disconnect(self.conn)


class ChatPage(Page):
    def __init__(self):
        super().__init__("Trò chuyện qua TLS", "Chạy một server, rồi kết nối hai cửa sổ client.")
        self.server = QProcess(self)
        self.server.setProcessChannelMode(QProcess.MergedChannels)
        self.server.readyReadStandardOutput.connect(self.log_server)
        self.server.finished.connect(self.server_stopped)
        self.worker = None
        self.switch = button("Bật server", self.toggle_server, True)
        self.link = button("Kết nối", self.toggle_client)
        self.box.addLayout(row(self.switch, self.link, button(
            "Mở client khác", self.new_client, True)))
        self.history = output()
        self.history.setPlaceholderText("Tin nhắn và nhật ký server")
        self.box.addWidget(self.history)
        self.message = QLineEdit()
        self.message.setPlaceholderText("Nhập tin nhắn và nhấn Enter")
        self.message.returnPressed.connect(self.send)
        self.submit = button("Gửi", self.send)
        self.box.addLayout(row(self.message, self.submit))
        self.enable_input(False)

    def enable_input(self, state):
        self.message.setEnabled(state)
        self.submit.setEnabled(state)

    def toggle_server(self):
        if self.server.state() != QProcess.NotRunning:
            self.server.kill()
        elif not chat.CERT.exists():
            self.report("Chạy ssl/certificates/make-cert.bat trước.", True)
        else:
            self.server.start(sys.executable, ["-X", "utf8", "-u", str(ROOT / "ssl/server.py")])
            self.switch.setText("Dừng server")

    def log_server(self):
        data = bytes(self.server.readAllStandardOutput()).decode("utf-8", "replace").strip()
        if data:
            self.history.appendPlainText("[Server] " + data)

    def server_stopped(self):
        self.switch.setText("Bật server")
        self.history.appendPlainText("[Server] Đã dừng.")

    def new_client(self):
        QProcess.startDetached(sys.executable, [str(ROOT / "gui.py"), "--chat"])

    def toggle_client(self):
        self.link.setEnabled(False)
        if self.worker:
            self.worker.stop()
            return
        self.report("Đang kết nối đến localhost:12345…")
        self.worker = Listener()
        self.worker.ready.connect(self.connected)
        self.worker.received.connect(lambda text: self.history.appendPlainText("Nhận  ·  " + text))
        self.worker.problem.connect(lambda text: self.history.appendPlainText(text))
        self.worker.finished.connect(self.disconnected)
        self.worker.start()

    def connected(self, version):
        self.link.setText("Ngắt kết nối")
        self.link.setEnabled(True)
        self.enable_input(True)
        self.report(f"Đã kết nối đến localhost:12345 qua {version}.")
        self.message.setFocus()

    def disconnected(self):
        self.enable_input(False)
        self.link.setEnabled(True)
        self.link.setText("Kết nối")
        self.worker = None
        self.report("Đã ngắt kết nối. Xem nhật ký bên dưới.")

    def send(self):
        text = self.message.text()
        if not self.worker or not text:
            return
        try:
            chat.send_message(self.worker.conn, text)
            self.history.appendPlainText("Bạn  ·  " + text)
            self.message.clear()
        except (OSError, ValueError) as error:
            self.report(str(error), True)

    def shutdown(self):
        if self.server.state() != QProcess.NotRunning:
            self.server.kill()
            self.server.waitForFinished(2000)
        if self.worker:
            self.worker.stop()
            self.worker.wait()


class ChainPage(Page):
    def __init__(self):
        super().__init__("Mô phỏng blockchain", "Dùng dữ liệu mẫu hoặc tự nhập giao dịch rồi tạo khối.")
        self.sender, self.receiver, self.amount = QLineEdit(), QLineEdit(), QLineEdit()
        for field, hint in zip((self.sender, self.receiver, self.amount),
                               ("Người gửi", "Người nhận", "Số tiền")):
            field.setPlaceholderText(hint)
        self.box.addLayout(row(self.sender, self.receiver, self.amount, button("Thêm giao dịch", self.add)))
        self.box.addLayout(row(button("Mẫu trang 165", self.sample, True),
                               button("Tạo khối", self.mine), button("Kiểm tra chuỗi", self.refresh, True),
                               button("Tạo lại", self.reset, True)))
        self.view = output()
        self.box.addWidget(self.view)
        self.sample()

    def refresh(self):
        pending = self.model.current_transactions
        self.view.setPlainText(describe(self.model) + (f"\n\nGiao dịch chờ: {pending}" if pending else ""))
        self.report(f"Số khối: {len(self.model.chain)}    ·    Giao dịch chờ: {len(pending)}"
                    f"    ·    Is Blockchain Valid: {self.model.is_chain_valid(self.model.chain)}")

    def sample(self):
        self.model = demo()
        self.refresh()

    def reset(self):
        self.model = Blockchain()
        self.refresh()

    def add(self):
        try:
            value = float(self.amount.text().replace(",", "."))
            self.model.add_transaction(self.sender.text(), self.receiver.text(),
                                       int(value) if value.is_integer() else value)
        except (ValueError, OverflowError):
            self.report("Hãy nhập tên hai bên và số tiền dương hợp lệ.", True)
            return
        for field in (self.sender, self.receiver, self.amount):
            field.clear()
        self.refresh()

    def mine(self):
        if not self.model.current_transactions:
            self.report("Hãy thêm giao dịch trước khi tạo khối.", True)
            return
        self.model.mine()
        self.refresh()


class ImagePage(Page):
    def __init__(self):
        super().__init__("Giấu tin trong ảnh", "Ảnh gốc được giữ nguyên. Ảnh chứa tin phải lưu ở dạng PNG.")
        self.folder = ROOT / "img-hidden"
        self.source = self.folder / "image.jpg"
        self.result = self.folder / "encoded_image.png"
        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignCenter)
        self.box.addWidget(self.preview, 1)
        self.name = QLabel()
        self.box.addLayout(row(button("Chọn ảnh", self.choose, True), self.name))
        self.text = QLineEdit()
        self.text.setPlaceholderText("Thông điệp cần giấu")
        self.box.addWidget(self.text)
        self.box.addLayout(row(button("Giấu và lưu PNG", self.hide_text),
                               button("Đọc ảnh vừa lưu", lambda: self.read(self.result), True),
                               button("Đọc ảnh đã chọn", lambda: self.read(self.source), True)))
        self.answer = output()
        self.answer.setMaximumHeight(95)
        self.box.addWidget(self.answer)
        self.display_image(self.source)

    def display_image(self, path):
        self.name.setText(f"Đang chọn: {path.name}")
        self.name.setToolTip(str(path))
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            self.preview.setText("Hãy chọn ảnh JPEG hoặc PNG.")
        else:
            self.preview.setPixmap(pixmap.scaled(480, 214, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def choose(self):
        path, _ = QFileDialog.getOpenFileName(self, "Chọn ảnh", str(self.folder),
                                              "Ảnh (*.jpg *.jpeg *.png *.bmp)")
        if path:
            self.source = Path(path)
            self.display_image(self.source)
            self.answer.clear()

    def hide_text(self):
        if not self.text.text():
            self.report("Hãy nhập thông điệp.", True)
            return
        try:
            steg.encode_image(self.source, self.text.text(), self.result)
            self.answer.clear()
            self.report("Đã lưu img-hidden/encoded_image.png. Nhấn Đọc ảnh vừa lưu để kiểm tra.")
        except (OSError, ValueError) as error:
            self.report(str(error), True)

    def read(self, path):
        self.answer.clear()
        try:
            self.answer.setPlainText(unsteg.decode_image(path))
            self.report(f"Đã đọc thông điệp trong {path.name}.")
        except (OSError, ValueError) as error:
            self.report(str(error), True)


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lab 05  ·  Ứng dụng bảo mật")
        self.resize(890, 660)
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.chat = ChatPage()
        for title, page in [("01   Base64", Base64Page()), ("02   SSL / TLS", self.chat),
                            ("03   Blockchain", ChainPage()), ("04   Giấu tin", ImagePage())]:
            self.tabs.addTab(page, title)
        if "--chat" in sys.argv:
            self.tabs.setCurrentIndex(1)
        self.setStyleSheet("""
            QWidget {font: 10.5pt 'Segoe UI'; color: #183044; background: #f4f7fb;}
            QTabWidget::pane {border: 0;}
            QTabBar::tab {padding: 13px 22px; background: #e1eaf1;}
            QTabBar::tab:selected {background: #143954; color: white;}
            QLabel#heading {font: bold 17pt 'Segoe UI';}
            QPushButton {background: #096b62; color: white; padding: 9px 14px;
                         border: 1px solid #096b62; border-radius: 6px;}
            QPushButton[secondary=true] {background: #ffffff; color: #175854;}
            QPushButton:hover {background: #175854; color: white;}
            QPushButton:disabled {background: #dde5ec; color: #607487; border-color: #ced8df;}
            QPlainTextEdit, QLineEdit {background: white; padding: 8px; border-radius: 5px;
                                       border: 1px solid #b9cbd8; selection-background-color: #146858;}
            QPlainTextEdit:focus, QLineEdit:focus {border: 1px solid #096b62;}
        """)

    def closeEvent(self, event):
        self.chat.shutdown()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
