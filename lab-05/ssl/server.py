"""Chat TLS tại localhost. Mỗi client có một luồng xử lý."""
import socket
import ssl
import threading
from pathlib import Path

ADDRESS = ("localhost", 12345)
CERT_DIR = Path(__file__).resolve().parent / "certificates"
clients = {}
clients_lock = threading.Lock()


def server_context():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(CERT_DIR / "server-cert.crt", CERT_DIR / "server-key.key")
    return context


def broadcast(sender, data):
    with clients_lock:
        peers = list(clients.items())
    for peer, lock in peers:
        if peer is sender:
            continue
        try:
            with lock:
                peer.sendall(data)
        except OSError:
            with clients_lock:
                clients.pop(peer, None)


def handle_client(raw, address, context):
    try:
        raw.settimeout(10)
        with context.wrap_socket(raw, server_side=True) as conn:
            conn.settimeout(None)
            with clients_lock:
                clients[conn] = threading.Lock()
            try:
                print(f"Đã kết nối với: {address} {conn.version()}", flush=True)
                # Mỗi tin nhắn được kết thúc bằng một ký tự xuống dòng.
                with conn.makefile("rb") as stream:
                    while True:
                        data = stream.readline(65537)
                        if not data or not data.endswith(b"\n") or len(data) > 65536:
                            break
                        print(f"Nhận: {data[:-1].decode('utf-8')}", flush=True)
                        broadcast(conn, data)
            finally:
                with clients_lock:
                    clients.pop(conn, None)
                print(f"Đã ngắt kết nối: {address}", flush=True)
    except (OSError, UnicodeError) as error:
        print("Lỗi kết nối:", error, flush=True)
    finally:
        raw.close()


def main():
    context = server_context()
    with socket.create_server(ADDRESS, backlog=5) as server:
        print("Server đang chờ kết nối tại localhost:12345", flush=True)
        while True:
            conn, address = server.accept()
            threading.Thread(target=handle_client, args=(conn, address, context),
                             daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Đã dừng server.")
    except FileNotFoundError:
        raise SystemExit("Hãy chạy certificates/make-cert.bat trước.")
    except OSError as error:
        raise SystemExit(f"Lỗi server: {error}")
