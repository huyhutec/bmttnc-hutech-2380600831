"""Đọc khóa công khai của server và tính bí mật chung theo bài 4.6.2."""
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh

from server import PUBLIC_KEY_FILE


def generate_client_key_pair(parameters):
    private_key = parameters.generate_private_key()
    return private_key, private_key.public_key()


def derive_shared_secret(private_key, server_public_key):
    return private_key.exchange(server_public_key)


def exchange():
    server_key = serialization.load_pem_public_key(PUBLIC_KEY_FILE.read_bytes())
    if not isinstance(server_key, dh.DHPublicKey):
        raise ValueError("Cần khóa công khai Diffie–Hellman từ server.py.")
    private_key, public_key = generate_client_key_pair(server_key.parameters())
    return public_key, derive_shared_secret(private_key, server_key)


def main():
    try:
        _, shared_secret = exchange()
    except FileNotFoundError:
        raise SystemExit("Hãy chạy server.py trong dh_key_pair trước.")
    except ValueError as error:
        raise SystemExit(f"Khóa DH không hợp lệ. {error}")
    print("Shared Secret:", shared_secret.hex())


if __name__ == "__main__":
    main()
