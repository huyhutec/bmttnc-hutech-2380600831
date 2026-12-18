"""Sinh cặp khóa Diffie–Hellman và lưu khóa công khai cạnh file này."""
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh

PUBLIC_KEY_FILE = Path(__file__).resolve().with_name("server_public_key.pem")


def generate_dh_parameters():
    return dh.generate_parameters(generator=2, key_size=2048)


def generate_server_key_pair(parameters):
    private_key = parameters.generate_private_key()
    return private_key, private_key.public_key()


def create_server_key():
    private_key, public_key = generate_server_key_pair(generate_dh_parameters())
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    PUBLIC_KEY_FILE.write_bytes(pem)
    return private_key


def main():
    print("Đang tạo tham số DH 2048 bit...", flush=True)
    create_server_key()
    print(f"Đã lưu {PUBLIC_KEY_FILE}")


if __name__ == "__main__":
    main()
