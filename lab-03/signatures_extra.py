import sys
from functools import partial
from pathlib import Path

from PyQt5 import QtWidgets, uic

from http_client import call_api

FORM = Path(__file__).with_name("ui") / "signatures_extra.ui"


def run_action(page, algorithm, action, signature_box):
    try:
        label = algorithm.upper()
        if action == "generate_keys":
            data = call_api(algorithm, action)
            status = data["message"]
        else:
            payload = {"message": page.message.toPlainText()}
            if action == "verify":
                payload["signature"] = signature_box.toPlainText()
            data = call_api(algorithm, action, payload)
            if action == "sign":
                signature_box.setPlainText(data["signature"])
                status = "Đã ký."
            else:
                status = "Chữ ký hợp lệ." if data["is_verified"] else "Chữ ký không hợp lệ."
        page.status.setText(f"{label} · {status}")
    except ValueError as error:
        page.status.setText(str(error))


def main():
    app = QtWidgets.QApplication(sys.argv)
    page = uic.loadUi(str(FORM))
    page.resize(670, 430)

    for algorithm in ("rsa", "ecc"):
        signature_box = getattr(page, algorithm + "Signature")
        for suffix, action in (("Generate", "generate_keys"), ("Sign", "sign"), ("Verify", "verify")):
            button = getattr(page, algorithm + suffix)
            button.clicked.connect(partial(run_action, page, algorithm, action, signature_box))

    page.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
