from blockchain import Blockchain


def demo():
    my_blockchain = Blockchain()
    my_blockchain.add_transaction("Alice", "Bob", 10)
    my_blockchain.add_transaction("Bob", "Charlie", 5)
    my_blockchain.add_transaction("Charlie", "Alice", 3)
    my_blockchain.mine()
    return my_blockchain


def describe(model):
    lines = []
    for block in model.chain:
        lines.extend([
            f"Block #{block.index}",
            f"Timestamp: {block.timestamp}",
            f"Transactions: {block.transactions}",
            f"Proof: {block.proof}",
            f"Previous Hash: {block.previous_hash}",
            f"Hash: {block.hash}",
            "-" * 40,
        ])
    lines.append(f"Is Blockchain Valid: {model.is_chain_valid(model.chain)}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(describe(demo()))
