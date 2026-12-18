"""Mở rộng 04. Server nhận văn bản và trả về bản mã AES-GCM."""
import base64

import tornado.ioloop
import tornado.web
import tornado.websocket
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


def encode(data):
    return base64.b64encode(data).decode("ascii")


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_GCM, nonce=get_random_bytes(12))
    ciphertext, tag = cipher.encrypt_and_digest(message.encode("utf-8"))
    return {
        "nonce": encode(cipher.nonce),
        "ciphertext": encode(ciphertext),
        "tag": encode(tag),
    }


class EncryptionServer(tornado.websocket.WebSocketHandler):
    def initialize(self, key):
        self.key = key

    async def on_message(self, message):
        if not isinstance(message, str):
            await self.write_message({"error": "Cần gửi chuỗi văn bản."})
            return
        result = encrypt_message(self.key, message)
        await self.write_message(result)
        print(f"Đã trả bản mã cho {self.request.remote_ip}", flush=True)


def main():
    key = get_random_bytes(32)
    app = tornado.web.Application([
        (r"/encrypt/", EncryptionServer, {"key": key}),
    ])
    app.listen(8889, address="127.0.0.1")
    print("ws://localhost:8889/encrypt/", flush=True)
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Đã dừng server.")
