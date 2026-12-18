"""Máy khách chat. Hai phía dùng chung cách đóng gói TCP và mã hóa AES."""
import socket
import threading
from contextlib import suppress

from Crypto.Cipher import PKCS1_OAEP
from Crypto.PublicKey import RSA

from server import ADDRESS, decrypt_message, encrypt_message, receive_packet, send_packet


def connect():
    client_key = RSA.generate(2048)
    sock = socket.create_connection(ADDRESS, timeout=10)
    try:
        # Đọc khóa công khai server theo thứ tự bắt tay trong bài thực hành.
        RSA.import_key(receive_packet(sock))
        send_packet(sock, client_key.publickey().export_key(format="PEM"))
        aes_key = PKCS1_OAEP.new(client_key).decrypt(receive_packet(sock))
        sock.settimeout(None)
        return sock, aes_key
    except Exception:
        sock.close()
        raise


def receive_messages(sock, key, display):
    while True:
        display(decrypt_message(key, receive_packet(sock)))


def disconnect(sock):
    with suppress(OSError):
        sock.shutdown(socket.SHUT_RDWR)
    sock.close()


def main():
    sock, key = connect()
    closed = threading.Event()

    def listen():
        try:
            receive_messages(sock, key, lambda text: print(f"\nReceived: {text}", flush=True))
        except (EOFError, OSError, ValueError):
            if not closed.is_set():
                print("\nKết nối đã đóng. Nhấn Enter để thoát.", flush=True)
        finally:
            closed.set()

    receiver = threading.Thread(target=listen, daemon=True)
    receiver.start()
    try:
        while not closed.is_set():
            message = input("Enter message ('exit' to quit): ")
            if closed.is_set():
                break
            send_packet(sock, encrypt_message(key, message))
            if message == "exit":
                break
    finally:
        closed.set()
        disconnect(sock)
        receiver.join(timeout=1)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
    except (OSError, ValueError) as error:
        raise SystemExit(f"Kiểm tra server tại localhost:12345. {error}")
