from pathlib import Path

import ecdsa


class ECCCipher:
    keys_dir = Path(__file__).resolve().parent / "keys"

    def generate_keys(self):
        private_key = ecdsa.SigningKey.generate()
        public_key = private_key.get_verifying_key()
        self.keys_dir.mkdir(parents=True, exist_ok=True)
        (self.keys_dir / "privateKey.pem").write_bytes(private_key.to_pem())
        (self.keys_dir / "publicKey.pem").write_bytes(public_key.to_pem())

    def load_keys(self):
        private_key = ecdsa.SigningKey.from_pem(
            (self.keys_dir / "privateKey.pem").read_bytes()
        )
        public_key = ecdsa.VerifyingKey.from_pem(
            (self.keys_dir / "publicKey.pem").read_bytes()
        )
        return private_key, public_key

    def sign(self, message, key):
        return key.sign(message.encode("utf-8"))

    def verify(self, message, signature, key):
        try:
            return key.verify(signature, message.encode("utf-8"))
        except ecdsa.BadSignatureError:
            return False
