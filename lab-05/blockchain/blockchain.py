"""Mô phỏng Proof of Work theo mục 5.5.3."""
import hashlib
import math
import time

from block import Block


class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        self.create_block(proof=1, previous_hash="0")

    def create_block(self, proof, previous_hash):
        block = Block(len(self.chain) + 1, previous_hash, time.time(),
                      self.current_transactions, proof)
        self.current_transactions = []
        self.chain.append(block)
        return block

    def get_previous_block(self):
        return self.chain[-1]

    @staticmethod
    def valid_proof(proof, previous_proof):
        difference = proof**2 - previous_proof**2
        digest = hashlib.sha256(str(difference).encode()).hexdigest()
        return digest.startswith("0000")

    def proof_of_work(self, previous_proof):
        proof = 1
        while not self.valid_proof(proof, previous_proof):
            proof += 1
        return proof

    def add_transaction(self, sender, receiver, amount):
        if not sender.strip() or not receiver.strip():
            raise ValueError("Cần nhập cả người gửi và người nhận.")
        if not math.isfinite(amount) or amount <= 0:
            raise ValueError("Số tiền phải là một số dương hữu hạn.")
        self.current_transactions.append({
            "sender": sender.strip(), "receiver": receiver.strip(), "amount": amount
        })
        return self.get_previous_block().index + 1

    def mine(self):
        previous = self.get_previous_block()
        proof = self.proof_of_work(previous.proof)
        self.add_transaction("Genesis", "Miner", 1)
        return self.create_block(proof, previous.hash)

    def is_chain_valid(self, chain):
        if not chain:
            return False
        first = chain[0]
        if first.previous_hash != "0" or first.proof != 1 or first.transactions:
            return False
        for i, block in enumerate(chain):
            # Tính lại cả hash khối cuối để phát hiện giao dịch bị sửa.
            if block.index != i + 1 or block.hash != block.calculate_hash():
                return False
            if i:
                previous = chain[i - 1]
                if block.previous_hash != previous.hash:
                    return False
                if not self.valid_proof(block.proof, previous.proof):
                    return False
        return True
