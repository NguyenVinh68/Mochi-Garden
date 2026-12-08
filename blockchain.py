"""Bitcoin-inspired monetary rules and SHA-256 chain primitives."""

from __future__ import annotations

import hashlib
import json
import time
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

MAX_SUPPLY_COINS = 21_000_000
DECIMAL_PLACES = 8
SATOSHIS_PER_COIN = 100_000_000
MAX_SUPPLY_SATS = MAX_SUPPLY_COINS * SATOSHIS_PER_COIN
HALVING_INTERVAL = 210_000
INITIAL_BLOCK_REWARD_SATS = 50 * SATOSHIS_PER_COIN
STARTING_GRANT_SATS = 5 * SATOSHIS_PER_COIN  # 5 VCO; enough for five starter boxes.
BOX_PRICE_SATS = SATOSHIS_PER_COIN  # 1 VCO per blindbox.
MINING_DIFFICULTY = 3


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def coins_to_sats(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("Số coin không hợp lệ.")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Số coin không hợp lệ.") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Số coin phải lớn hơn 0.")
    quantized = amount.quantize(Decimal("0.00000001"), rounding=ROUND_HALF_UP)
    if amount != quantized:
        raise ValueError("VCO hỗ trợ tối đa 8 chữ số thập phân.")
    return int(quantized * SATOSHIS_PER_COIN)


def legacy_amount_to_sats(value: Any) -> int:
    try:
        amount = Decimal(str(value or 0))
        if not amount.is_finite():
            return 0
        return int((amount * SATOSHIS_PER_COIN).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except (InvalidOperation, TypeError, ValueError):
        return 0


def sats_to_text(satoshis: int) -> str:
    sign = "-" if satoshis < 0 else ""
    whole, fraction = divmod(abs(int(satoshis)), SATOSHIS_PER_COIN)
    return f"{sign}{whole}.{fraction:08d}"


def sats_to_number(satoshis: int) -> float:
    return int(satoshis) / SATOSHIS_PER_COIN


def block_subsidy_sats(height: int) -> int:
    halvings = max(0, int(height)) // HALVING_INTERVAL
    if halvings >= 64:
        return 0
    return INITIAL_BLOCK_REWARD_SATS >> halvings


class Block:
    def __init__(self, index: int, previous_hash: str, timestamp: float, data: Any, nonce: int = 0):
        self.index = int(index)
        self.previous_hash = str(previous_hash)
        self.timestamp = float(timestamp)
        self.data = data
        self.nonce = int(nonce)
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        body = {
            "index": self.index,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "data": self.data,
            "nonce": self.nonce,
        }
        return hashlib.sha256(canonical_json(body)).hexdigest()

    def as_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "data": self.data,
            "nonce": self.nonce,
            "hash": self.hash,
        }

    @classmethod
    def from_dict(cls, item: dict[str, Any]) -> "Block":
        block = cls(
            item["index"],
            item["previous_hash"],
            item["timestamp"],
            item["data"],
            item.get("nonce", 0),
        )
        block.hash = item.get("hash", block.hash)
        return block


def new_ledger() -> dict[str, Any]:
    genesis = Block(0, "0", time.time(), "VietCoin Garden · khối khởi nguyên")
    return {
        "difficulty": MINING_DIFFICULTY,
        "chain": [genesis.as_dict()],
        "pending_transactions": [],
        "wallets": {
            "SHOP": {"label": "Cửa hàng Blindbox", "owner_id": None, "system": True},
            "MARKET": {"label": "Kho trao đổi", "owner_id": None, "system": True},
        },
        "staked": {},
        "owned_nfts": {},
    }


def normalize_ledger(ledger: dict[str, Any]) -> dict[str, Any]:
    ledger.setdefault("difficulty", MINING_DIFFICULTY)
    ledger.setdefault("chain", new_ledger()["chain"])
    ledger.setdefault("pending_transactions", [])
    ledger.setdefault("wallets", {})
    ledger.setdefault("staked", {})
    ledger.setdefault("owned_nfts", {})
    ledger["wallets"].setdefault(
        "SHOP", {"label": "Cửa hàng Blindbox", "owner_id": None, "system": True}
    )
    ledger["wallets"].setdefault(
        "MARKET", {"label": "Kho trao đổi", "owner_id": None, "system": True}
    )
    return ledger


def amount_sats(transaction: dict[str, Any]) -> int:
    if "amount_sats" in transaction:
        try:
            return int(transaction["amount_sats"])
        except (TypeError, ValueError):
            return 0
    return legacy_amount_to_sats(transaction.get("amount", 0))


def balance_sats(ledger: dict[str, Any], address: str, include_pending: bool = True) -> int:
    total = 0
    for block in ledger["chain"]:
        for transaction in block.get("data", []) if isinstance(block.get("data"), list) else []:
            amount = amount_sats(transaction)
            if transaction.get("sender") == address:
                total -= amount
            if transaction.get("receiver") == address:
                total += amount
    if include_pending:
        for transaction in ledger["pending_transactions"]:
            if transaction.get("sender") == address:
                total -= amount_sats(transaction)
    stake = legacy_amount_to_sats(ledger["staked"].get(address, 0))
    return total - stake


def issued_supply_sats(ledger: dict[str, Any]) -> int:
    issued = 0
    for block in ledger["chain"]:
        for transaction in block.get("data", []) if isinstance(block.get("data"), list) else []:
            if transaction.get("kind") in {"mint", "mining_reward"}:
                issued += amount_sats(transaction)
    return issued


def append_block(
    ledger: dict[str, Any],
    transactions: list[dict[str, Any]],
    difficulty: int | None = None,
) -> tuple[dict[str, Any], float]:
    if not transactions:
        raise ValueError("Không có bản ghi để đóng thành khối.")
    previous = Block.from_dict(ledger["chain"][-1])
    block = Block(len(ledger["chain"]), previous.hash, time.time(), transactions)
    zeros = max(0, min(6, int(difficulty if difficulty is not None else ledger["difficulty"])))
    target = "0" * zeros
    started = time.perf_counter()
    while not block.hash.startswith(target):
        block.nonce += 1
        block.hash = block.calculate_hash()
    result = block.as_dict()
    ledger["chain"].append(result)
    return result, round(time.perf_counter() - started, 4)


def validate_chain(ledger: dict[str, Any]) -> tuple[bool, str]:
    blocks = [Block.from_dict(item) for item in ledger.get("chain", [])]
    if not blocks:
        return False, "Chuỗi chưa có khối khởi nguyên."
    if blocks[0].index != 0 or blocks[0].previous_hash != "0":
        return False, "Khối khởi nguyên không hợp lệ."
    difficulty = int(ledger.get("difficulty", MINING_DIFFICULTY))
    for index, block in enumerate(blocks):
        if block.hash != block.calculate_hash():
            return False, f"Hash của khối #{index} không khớp dữ liệu."
        if index == 0:
            continue
        previous = blocks[index - 1]
        if block.index != index or block.previous_hash != previous.hash:
            return False, f"Liên kết của khối #{index} đã bị thay đổi."
        if not block.hash.startswith("0" * difficulty):
            return False, f"Khối #{index} chưa đạt độ khó đào."
        if block.timestamp < previous.timestamp:
            return False, f"Thời gian của khối #{index} không hợp lệ."
    return True, "Tất cả khối và liên kết đều nguyên vẹn."
