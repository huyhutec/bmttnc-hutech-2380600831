"""Tornado phát cùng một tên trái cây cho tất cả client mỗi 3 giây."""
import random

import tornado.ioloop
import tornado.web
import tornado.websocket


class WebSocketServer(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        self.clients.add(self)

    def on_close(self):
        self.clients.discard(self)

    @classmethod
    async def send_message(cls, message):
        print(f"Sending message {message} to {len(cls.clients)} client(s).", flush=True)
        for client in tuple(cls.clients):
            try:
                await client.write_message(message)
            except tornado.websocket.WebSocketClosedError:
                cls.clients.discard(client)


class RandomWordSelector:
    def __init__(self, word_list):
        self.word_list = word_list

    def sample(self):
        return random.choice(self.word_list)


def main():
    app = tornado.web.Application(
        [(r"/websocket/", WebSocketServer)],
        websocket_ping_interval=10,
        websocket_ping_timeout=10,
    )
    app.listen(8888, address="127.0.0.1")
    selector = RandomWordSelector(["apple", "banana", "orange", "grape", "melon"])
    timer = tornado.ioloop.PeriodicCallback(
        lambda: WebSocketServer.send_message(selector.sample()), 3000
    )
    timer.start()
    print("ws://localhost:8888/websocket/", flush=True)
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Đã dừng server.")
