import socket
import ssl
import threading
from contextlib import suppress
from pathlib import Path

ADDRESS = ("localhost", 12345)
CERT = Path(__file__).resolve().parent / "certificates" / "server-cert.crt"


def connect():
    context = ssl.create_default_context(cafile=str(CERT))
    raw = socket.create_connection(ADDRESS, timeout=8)
    try:
        conn = context.wrap_socket(raw, server_hostname="localhost")
        conn.settimeout(None)
        return conn
    except Exception:
        raw.close()
        raise


def send_message(conn, text):
    data = text.encode("utf-8")
    if b"\n" in data or len(data) > 65535:
        raise ValueError("Chỉ gửi một dòng, tối đa 65535 byte UTF-8.")
    conn.sendall(data + b"\n")


def receive_data(conn, display=print):
    with conn.makefile("rb") as stream:
        for line in stream:
            display(line.rstrip(b"\n").decode("utf-8"))


def disconnect(conn):
    with suppress(OSError):
        conn.shutdown(socket.SHUT_RDWR)
    conn.close()


def main():
    conn = connect()
    print("Đã kết nối:", conn.version(), "· Gõ exit để thoát.")
    done = threading.Event()

    def listen():
        try:
            receive_data(conn, lambda text: print("\nNhận:", text, flush=True))
        except OSError:
            pass
        finally:
            if not done.is_set():
                print("\nServer đã đóng. Nhấn Enter để thoát.")
            done.set()

    worker = threading.Thread(target=listen, daemon=True)
    worker.start()
    try:
        while not done.is_set():
            message = input("Nhập tin nhắn: ")
            if message == "exit" or done.is_set():
                break
            if message:
                send_message(conn, message)
    finally:
        done.set()
        disconnect(conn)
        worker.join(timeout=1)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
    except FileNotFoundError:
        raise SystemExit("Thiếu chứng chỉ. Chạy certificates/make-cert.bat trước.")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Kiểm tra server tại localhost:12345. {error}")
