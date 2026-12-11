import rsa
from flask import Flask, jsonify, request

from cipher.rsa import RSACipher
from cipher.ecc import ECCCipher

app = Flask(__name__)
rsa_cipher = RSACipher()
ecc_cipher = ECCCipher()


def json_text(field):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get(field), str):
        raise ValueError(f"Expected JSON string field: {field}")
    if not data[field].strip():
        raise ValueError(f"Empty field: {field}")
    return data[field]


def require_key_type(expected):
    if json_text("key_type") != expected:
        raise ValueError(f"key_type must be {expected}")


@app.errorhandler(FileNotFoundError)
def missing_keys(_error):
    return jsonify(error="Generate Keys first."), 409


@app.errorhandler(ValueError)
@app.errorhandler(OverflowError)
@app.errorhandler(rsa.DecryptionError)
def invalid_input(error):
    if isinstance(error, OverflowError):
        detail = "Message too long for this RSA key. Use up to 245 UTF-8 bytes."
    elif isinstance(error, rsa.DecryptionError):
        detail = "Invalid ciphertext or incorrect RSA private key."
    else:
        detail = str(error)
    return jsonify(error=detail), 400


@app.get("/api/rsa/generate_keys")
def rsa_generate_keys():
    rsa_cipher.generate_keys()
    return jsonify(message="Keys generated successfully")


@app.post("/api/rsa/encrypt")
def rsa_encrypt():
    message = json_text("message")
    require_key_type("public")
    _, public_key = rsa_cipher.load_keys()
    return jsonify(encrypted_message=rsa_cipher.encrypt(message, public_key).hex())


@app.post("/api/rsa/decrypt")
def rsa_decrypt():
    ciphertext = bytes.fromhex(json_text("ciphertext"))
    require_key_type("private")
    private_key, _ = rsa_cipher.load_keys()
    return jsonify(decrypted_message=rsa_cipher.decrypt(ciphertext, private_key))


@app.post("/api/rsa/sign")
def rsa_sign_message():
    message = json_text("message")
    private_key, _ = rsa_cipher.load_keys()
    return jsonify(signature=rsa_cipher.sign(message, private_key).hex())


@app.post("/api/rsa/verify")
def rsa_verify_signature():
    message = json_text("message")
    signature = bytes.fromhex(json_text("signature"))
    _, public_key = rsa_cipher.load_keys()
    return jsonify(is_verified=rsa_cipher.verify(message, signature, public_key))


@app.get("/api/ecc/generate_keys")
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify(message="Keys generated successfully")


@app.post("/api/ecc/sign")
def ecc_sign_message():
    message = json_text("message")
    private_key, _ = ecc_cipher.load_keys()
    return jsonify(signature=ecc_cipher.sign(message, private_key).hex())


@app.post("/api/ecc/verify")
def ecc_verify_signature():
    message = json_text("message")
    signature = bytes.fromhex(json_text("signature"))
    _, public_key = ecc_cipher.load_keys()
    return jsonify(is_verified=ecc_cipher.verify(message, signature, public_key))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
