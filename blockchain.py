"""
PyChain - Blockchain core implementation
"""
import hashlib
import json
import time
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class Transaction:
    sender: str
    recipient: str
    amount: float
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    tx_type: str = "transfer"  # "transfer" | "deploy" | "call"

    def to_dict(self) -> dict:
        return asdict(self)

    def hash(self) -> str:
        tx_str = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(tx_str.encode()).hexdigest()


@dataclass
class Block:
    index: int
    transactions: List[Transaction]
    previous_hash: str
    timestamp: float = field(default_factory=time.time)
    nonce: int = 0
    hash: str = ""

    def compute_hash(self) -> str:
        block_dict = {
            "index": self.index,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
        }
        block_str = json.dumps(block_dict, sort_keys=True)
        return hashlib.sha256(block_str.encode()).hexdigest()

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
            "hash": self.hash,
        }


class Blockchain:
    DIFFICULTY = 3
    MINING_REWARD = 10.0
    GENESIS_ADDRESS = "0x0000000000000000"

    def __init__(self):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.balances: Dict[str, float] = {}
        self._create_genesis_block()

    def _create_genesis_block(self):
        genesis = Block(
            index=0,
            transactions=[],
            previous_hash="0" * 64,
            timestamp=time.time(),
        )
        genesis.hash = genesis.compute_hash()
        self.chain.append(genesis)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def proof_of_work(self, block: Block) -> Block:
        block.nonce = 0
        computed_hash = block.compute_hash()
        target = "0" * self.DIFFICULTY
        while not computed_hash.startswith(target):
            block.nonce += 1
            computed_hash = block.compute_hash()
        block.hash = computed_hash
        return block

    def add_transaction(self, tx: Transaction) -> bool:
        # Validate balance for transfer transactions
        if tx.tx_type == "transfer":
            sender_balance = self.get_balance(tx.sender)
            if sender_balance < tx.amount:
                return False
        self.pending_transactions.append(tx)
        return True

    def mine_pending_transactions(self, miner_address: str) -> Optional[Block]:
        if not self.pending_transactions:
            return None

        # Add mining reward
        reward_tx = Transaction(
            sender=self.GENESIS_ADDRESS,
            recipient=miner_address,
            amount=self.MINING_REWARD,
            tx_type="transfer",
        )
        txs = self.pending_transactions + [reward_tx]

        block = Block(
            index=len(self.chain),
            transactions=txs,
            previous_hash=self.last_block.hash,
        )
        block = self.proof_of_work(block)
        self.chain.append(block)

        # Update balances
        for tx in txs:
            if tx.tx_type == "transfer":
                if tx.sender != self.GENESIS_ADDRESS:
                    self.balances[tx.sender] = self.balances.get(tx.sender, 0) - tx.amount
                self.balances[tx.recipient] = self.balances.get(tx.recipient, 0) + tx.amount

        self.pending_transactions = []
        return block

    def get_balance(self, address: str) -> float:
        return self.balances.get(address, 0.0)

    def fund_account(self, address: str, amount: float = 100.0):
        """Fund an account directly (faucet)"""
        self.balances[address] = self.balances.get(address, 0) + amount
        faucet_tx = Transaction(
            sender=self.GENESIS_ADDRESS,
            recipient=address,
            amount=amount,
            tx_type="transfer",
            data={"note": "faucet"},
        )
        self.pending_transactions.append(faucet_tx)

    def is_chain_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.compute_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True

    def get_transactions_for_address(self, address: str) -> List[Transaction]:
        txs = []
        for block in self.chain:
            for tx in block.transactions:
                if tx.sender == address or tx.recipient == address:
                    txs.append(tx)
        return txs

    def get_stats(self) -> dict:
        total_txs = sum(len(b.transactions) for b in self.chain)
        return {
            "blocks": len(self.chain),
            "total_transactions": total_txs,
            "pending_transactions": len(self.pending_transactions),
            "difficulty": self.DIFFICULTY,
            "is_valid": self.is_chain_valid(),
        }
