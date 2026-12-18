"""Mở rộng 03. Dùng lại các hàm trong năm file thực hành."""
import runpy
import sys
from pathlib import Path

from PyQt5.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QVBoxLayout, QWidget,
)

from blake2 import blake2
from md5_hash import md5
from md5_library import calculate_md5

# Hai tên file của giáo trình có dấu gạch ngang.
folder = Path(__file__).resolve().parent
calculate_sha256_hash = runpy.run_path(str(folder / "sha-256.py"))["calculate_sha256_hash"]
sha3 = runpy.run_path(str(folder / "sha-3.py"))["sha3"]


class HashWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hàm băm")
        self.resize(830, 580)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(10)
        layout.addWidget(QLabel("<h2>Đối chiếu hàm băm</h2>"))
        self.input = QPlainTextEdit()
        self.input.setPlaceholderText("Nhập văn bản UTF-8, ví dụ hutech university")
        layout.addWidget(self.input)
        self.calculate = QPushButton("Tính giá trị băm")
        self.calculate.clicked.connect(self.compute)
        layout.addWidget(self.calculate)
        self.outputs = []
        for label in ("MD5 tự viết", "MD5 thư viện", "SHA-256", "SHA3-256",
                      "BLAKE2b-512", "Mẫu trang 144"):
            row = QHBoxLayout()
            title = QLabel(label)
            title.setMinimumWidth(130)
            row.addWidget(title)
            box = QLineEdit(readOnly=True)
            row.addWidget(box)
            copy = QPushButton("Sao chép")
            copy.clicked.connect(lambda checked, field=box: QApplication.clipboard().setText(field.text()))
            row.addWidget(copy)
            self.outputs.append(box)
            layout.addLayout(row)
        self.status = QLabel()
        layout.addWidget(self.status)
        self.input.textChanged.connect(self.clear_results)
        self.clear_results()

    def clear_results(self):
        for field in self.outputs:
            field.clear()
        self.status.setText("Mẫu trang 144 dùng phép tính riêng của giáo trình.")

    def compute(self):
        text = self.input.toPlainText()
        data = text.encode("utf-8")
        results = (
            md5(data), calculate_md5(text), calculate_sha256_hash(text),
            sha3(data).hex(), blake2(data).hex(), md5(data, theo_de=True),
        )
        for box, digest in zip(self.outputs, results):
            box.setText(digest)
            box.setCursorPosition(0)
        check = "trùng nhau" if results[0] == results[1] else "khác nhau"
        self.status.setText(f"{len(data)} byte UTF-8 · Hai kết quả MD5 chuẩn {check}.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HashWindow()
    window.show()
    sys.exit(app.exec_())
