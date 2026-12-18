"""Mở rộng 04. Nhập văn bản và hiển thị phản hồi của server."""
import asyncio
import json

from tornado.httpclient import HTTPClientError
from tornado.iostream import StreamClosedError
from tornado.websocket import WebSocketClosedError, websocket_connect


async def main():
    connection = await websocket_connect("ws://localhost:8889/encrypt/", connect_timeout=5)
    try:
        while True:
            text = await asyncio.to_thread(input, "Nhập thông điệp (exit để thoát): ")
            if text == "exit":
                break
            await connection.write_message(text)
            response = await connection.read_message()
            if response is None:
                print("Server đã đóng kết nối.")
                break
            result = json.loads(response)
            if "error" in result:
                print(result["error"])
                continue
            print("AES-GCM (Base64)")
            print("Ciphertext:", result["ciphertext"])
            print("Nonce:", result["nonce"])
            print("Tag:", result["tag"])
    finally:
        connection.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, EOFError):
        pass
    except (OSError, HTTPClientError, StreamClosedError, WebSocketClosedError) as error:
        raise SystemExit(f"Kiểm tra server AES ở cổng 8889. {error}")
