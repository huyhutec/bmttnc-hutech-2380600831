import json
from pathlib import Path
from typing import Any, cast
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from PyQt5 import QtWidgets, uic

from caesar import Ui_CaesarForm

DESIGNED_FORMS = {"caesar.ui": Ui_CaesarForm}

UI = Path(__file__).resolve().parent / "ui"


def api(algorithm, action, **payload):
    port = 5000
    url = f"http://127.0.0.1:{port}/api/{algorithm}/{action}"
    req = Request(url, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=35) as response:
            return json.load(response)
    except HTTPError as exc:
        try:
            detail = json.load(exc).get("error")
        except ValueError:
            detail = None
        raise ValueError(detail or f"API trả về HTTP {exc.code}. Kiểm tra dữ liệu.") from exc
    except (URLError, TimeoutError) as exc:
        raise ValueError(f"Kiểm tra API đang chạy ở cổng {port}.") from exc



def load_form(filename):
    design = DESIGNED_FORMS.get(filename)
    if design is not None:
        window = QtWidgets.QMainWindow()
        ui = design()
        ui.setupUi(window)
        for name, widget in vars(ui).items():
            if isinstance(widget, QtWidgets.QWidget):
                setattr(window, name, widget)
        return cast(Any, window)
    # Qt Designer creates the named child widgets when loading the .ui file.
    return cast(Any, uic.loadUi(str(UI / filename)))


def bind(page, button, callback):
    def run():
        try:
            callback()
        except ValueError as exc:
            QtWidgets.QMessageBox.warning(page, page.windowTitle(), str(exc))
    button.clicked.connect(run)


def classic(page, alg, decrypt):
    text = (page.cipher if decrypt else page.plain).toPlainText()
    key_text = page.key.text().strip()
    if not text or not key_text:
        raise ValueError("Nhập văn bản và khóa.")
    key = key_text
    if alg == "caesar":
        if not (text.isascii() and text.isalpha()):
            raise ValueError("Caesar chỉ nhận chữ A–Z.")
        key = int(key_text)
    action = "decrypt" if decrypt else "encrypt"
    field = "cipher_text" if decrypt else "plain_text"
    result = api(alg, action, **{field: text, "key": key})
    suffix = "message" if alg == "caesar" else "text"
    target = page.plain if decrypt else page.cipher
    target.setPlainText(result[f"{action}ed_{suffix}"])


def build_form(index):
    if index != 0:
        raise ValueError("Only Caesar is available.")
    page = load_form("caesar.ui")
    bind(page, page.encrypt, lambda: classic(page, "caesar", False))
    bind(page, page.decrypt, lambda: classic(page, "caesar", True))
    return page


def main(start=None):
    app = QtWidgets.QApplication(sys.argv)
    if start is None:
        window = QtWidgets.QTabWidget()
        window.setWindowTitle("Lab 03")
        titles = ("Caesar",)
        for index, title in enumerate(titles):
            window.addTab(build_form(index), title)
    else:
        window = build_form(start)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
