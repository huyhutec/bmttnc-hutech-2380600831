"""Máy chủ chuyển tiếp tin nhắn của bài 4.6.1."""
import socket
import threading

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

ADDRESS = ("localhost", 12345)
MAX_PACKET = 1024 * 1024
clients = {}
clients_lock = threading.Lock()


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return cipher.iv + ciphertext


def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded = cipher.decrypt(encrypted_message[AES.block_size:])
    return unpad(padded, AES.block_size).decode("utf-8")


def receive_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        part = sock.recv(size - len(data))
        if not part:
            raise EOFError("Đã đóng kết nối")
        data.extend(part)
    return bytes(data)


def receive_packet(sock):
    # TCP có thể chia hoặc gộp dữ liệu. Đọc đúng số byte theo tiêu đề.
    size = int.from_bytes(receive_exact(sock, 4), "big")
    if not 0 < size <= MAX_PACKET:
        raise ValueError("Độ dài gói tin không hợp lệ")
    return receive_exact(sock, size)


def send_packet(sock, data):
    if not 0 < len(data) <= MAX_PACKET:
        raise ValueError("Độ dài gói tin không hợp lệ")
    sock.sendall(len(data).to_bytes(4, "big") + data)


def broadcast(sender, message):
    with clients_lock:
        recipients = list(clients.items())
    for peer, (key, write_lock) in recipients:
        if peer is sender:
            continue
        try:
            with write_lock:
                send_packet(peer, encrypt_message(key, message))
        except OSError:
            # Luồng đọc của kết nối này sẽ dọn danh sách khi socket đóng.
            try:
                peer.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def handle_client(client_socket, client_address, server_key):
    try:
        client_socket.settimeout(30)
        send_packet(client_socket, server_key.publickey().export_key(format="PEM"))
        public_key = RSA.import_key(receive_packet(client_socket)).publickey()
        aes_key = get_random_bytes(16)
        encrypted_key = PKCS1_OAEP.new(public_key).encrypt(aes_key)
        send_packet(client_socket, encrypted_key)
        client_socket.settimeout(None)
        with clients_lock:
            clients[client_socket] = (aes_key, threading.Lock())
        print(f"Connected with {client_address}", flush=True)
        while True:
            message = decrypt_message(aes_key, receive_packet(client_socket))
            print(f"Received from {client_address}: {message}", flush=True)
            broadcast(client_socket, message)
            if message == "exit":
                break
    except EOFError:
        pass
    except (OSError, ValueError, TypeError, IndexError) as error:
        print(f"{client_address}: {error}", flush=True)
    finally:
        with clients_lock:
            clients.pop(client_socket, None)
        client_socket.close()
        print(f"Connection with {client_address} closed", flush=True)


def main():
    server_key = RSA.generate(2048)
    with socket.create_server(ADDRESS, backlog=5) as server_socket:
        print("Server ready: localhost:12345", flush=True)
        while True:
            connection, address = server_socket.accept()
            threading.Thread(
                target=handle_client, args=(connection, address, server_key), daemon=True
            ).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Đã dừng server.")
    except OSError as error:
        raise SystemExit(f"Không thể mở server: {error}")
