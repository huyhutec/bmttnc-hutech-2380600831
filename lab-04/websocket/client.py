"""Đọc liên tục, tự kết nối lại khi server ngắt."""
import asyncio

from tornado.httpclient import HTTPClientError
from tornado.iostream import StreamClosedError
from tornado.websocket import websocket_connect


class WebSocketClient:
    async def connect_and_read(self):
        print("Reading...", flush=True)
        connection = await websocket_connect(
            "ws://localhost:8888/websocket/",
            ping_interval=10, ping_timeout=10, connect_timeout=5,
        )
        try:
            while True:
                message = await connection.read_message()
                if message is None:
                    return
                print(f"Received word from server: {message}", flush=True)
        finally:
            connection.close()

    async def start(self):
        while True:
            try:
                await self.connect_and_read()
            except (OSError, HTTPClientError, StreamClosedError) as error:
                print(f"Connection error: {error}", flush=True)
            print("Disconnected, retrying in 3 seconds...", flush=True)
            await asyncio.sleep(3)


if __name__ == "__main__":
    try:
        asyncio.run(WebSocketClient().start())
    except KeyboardInterrupt:
        print("Đã dừng client.")
