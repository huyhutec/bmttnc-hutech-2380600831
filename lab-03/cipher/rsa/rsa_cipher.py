from pathlib import Path

import rsa


class RSACipher:
    keys_dir = Path(__file__).resolve().parent / "keys"

    def generate_keys(self):
        public_key, private_key = rsa.newkeys(2048)
        self.keys_dir.mkdir(parents=True, exist_ok=True)
        (self.keys_dir / "privateKey.pem").write_bytes(private_key.save_pkcs1())
        (self.keys_dir / "publicKey.pem").write_bytes(public_key.save_pkcs1())

    def load_keys(self):
        private_key = rsa.PrivateKey.load_pkcs1(
            (self.keys_dir / "privateKey.pem").read_bytes()
        )
        public_key = rsa.PublicKey.load_pkcs1(
            (self.keys_dir / "publicKey.pem").read_bytes()
        )
        return private_key, public_key

    def encrypt(self, message, key):
        return rsa.encrypt(message.encode("utf-8"), key)

    def decrypt(self, ciphertext, key):
        return rsa.decrypt(ciphertext, key).decode("utf-8")

    def sign(self, message, key):
        return rsa.sign(message.encode("utf-8"), key, "SHA-256")

    def verify(self, message, signature, key):
        try:
            rsa.verify(message.encode("utf-8"), signature, key)
        except rsa.VerificationError:
            return False
        return True
