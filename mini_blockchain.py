
import hashlib
import json
import time


# STEP 1: Create a Block
class Block:

    def __init__(self, index, data, previousHash=""):
        self.index = index
        self.timestamp = time.time()
        self.data = data
        self.previousHash = previousHash
        self.nonce = 0
        self.hash = self.calculateHash()

    # STEP 2: Calculate SHA-256 hash
    def calculateHash(self):

        block_data = {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previousHash": self.previousHash,
            "nonce": self.nonce
        }

        encoded_data = json.dumps(
            block_data, sort_keys=True
        ).encode("utf-8")

        return hashlib.sha256(encoded_data).hexdigest()

    # STEP 6: Proof of Work
    def mineBlock(self, difficulty):

        target = "0" * difficulty

        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculateHash()


# Blockchain class
class Blockchain:

    def __init__(self):
        self.chain = [self.createGenesisBlock()]

    # STEP 3: Create genesis block
    def createGenesisBlock(self):
        return Block(0, "Genesis Block", "0")

    def getLatestBlock(self):
        return self.chain[-1]

    def addBlock(self, data):

        new_block = Block(
            len(self.chain),
            data,
            self.getLatestBlock().hash
        )

        self.chain.append(new_block)

    # STEP 4: Validate the blockchain
    def isChainValid(self):

        for i, current_block in enumerate(self.chain):

            # Verify the stored hash
            if current_block.hash != current_block.calculateHash():
                return False

            # Verify genesis block
            if i == 0:
                if current_block.previousHash != "0":
                    return False
                continue

            previous_block = self.chain[i - 1]

            # Verify the link to the previous block
            if current_block.previousHash != previous_block.hash:
                return False

        return True

    def displayChain(self):

        for block in self.chain:
            print("\nBlock:", block.index)
            print("Timestamp:", block.timestamp)
            print("Data:", block.data)
            print("Previous Hash:", block.previousHash)
            print("Nonce:", block.nonce)
            print("Hash:", block.hash)


# Create the blockchain
blockchain = Blockchain()

# Add three T1 customs transit records
blockchain.addBlock("T1-001|RAA101A|20000")
blockchain.addBlock("T1-002|RAA102A|25000")
blockchain.addBlock("T1-003|RAA103A|18000")

print("=== ORIGINAL BLOCKCHAIN ===")
blockchain.displayChain()

print("\n=== BLOCKCHAIN VALIDATION ===")
print("Valid chain:", blockchain.isChainValid())


# STEP 5: Tamper with Block 2
print("\n=== TAMPER ANALYSIS ===")

print("Original data:", blockchain.chain[2].data)

blockchain.chain[2].data = "T1-002|RAA102A|26000"

print("Modified data:", blockchain.chain[2].data)

print("Valid chain after tampering:",
      blockchain.isChainValid())


# STEP 6: Proof of Work experiment
print("\n=== PROOF OF WORK ===")

for difficulty in [3, 4, 5]:

    test_block = Block(
        1,
        "T1-001|RAA101A|20000",
        "0"
    )

    start_time = time.perf_counter()

    test_block.mineBlock(difficulty)

    end_time = time.perf_counter()

    print("\nDifficulty:", difficulty)
    print("Nonce:", test_block.nonce)
    print("Hash:", test_block.hash)
    print("Mining time:",
          round(end_time - start_time, 6),
          "seconds")


# STEP 7: Merkle Root Extension
def calculateMerkleRoot(transactions):

    if not transactions:
        raise ValueError("No transactions provided")

    hashes = [
        hashlib.sha256(tx.encode("utf-8")).digest()
        for tx in transactions
    ]

    while len(hashes) > 1:

        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])

        hashes = [
            hashlib.sha256(
                hashes[i] + hashes[i + 1]
            ).digest()
            for i in range(0, len(hashes), 2)
        ]

    return hashes[0].hex()


transactions = [
    "T1-001|RAA101A|20000",
    "T1-002|RAA102A|25000",
    "T1-003|RAA103A|18000",
    "T1-004|RAA104A|30000"
]

merkle_root = calculateMerkleRoot(transactions)

# Create another blockchain with multiple
# transactions and a Merkle root in each block
merkle_blockchain = Blockchain()

for i in range(3):

    block_transactions = transactions.copy()

    merkle_blockchain.addBlock({
        "batch": i + 1,
        "transactions": block_transactions,
        "merkleRoot": calculateMerkleRoot(
            block_transactions
        )
    })

print("\n=== MERKLE ROOT EXTENSION ===")
print("Merkle Root:", merkle_root)

merkle_blockchain.displayChain()

print("\nMerkle blockchain valid:",
      merkle_blockchain.isChainValid())
