"""Canonical hashing, hash-chaining, and deterministic SHA3-256 Merkle trees."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Sequence

GENESIS_PREV_HASH = "0" * 64
EMPTY_MERKLE_ROOT = "0" * 64


def canonical_json_bytes(obj: Any) -> bytes:
    """Serialize any JSON-compatible value into deterministic canonical UTF-8 bytes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha3_256_hex(data: bytes) -> str:
    return hashlib.sha3_256(data).hexdigest()


def compute_chain_hash(prev_hash: str, body: Dict[str, Any], parent_hashes_xor: str = GENESIS_PREV_HASH) -> str:
    """Compute chained event hash: SHA3-256(prev_hash | canonical_body | parent_hashes_xor)."""
    encoded = canonical_json_bytes(body)
    h = hashlib.sha3_256()
    h.update(prev_hash.encode("utf-8"))
    h.update(b"|")
    h.update(encoded)
    h.update(b"|")
    h.update(parent_hashes_xor.encode("utf-8"))
    return h.hexdigest()


def xor_hex_hashes(hex_strings: Sequence[str]) -> str:
    """Compute bitwise XOR over 64-char hex hashes for causal DAG parent linking."""
    if not hex_strings:
        return GENESIS_PREV_HASH
    result = int(hex_strings[0], 16)
    for item in hex_strings[1:]:
        result ^= int(item, 16)
    return format(result, "064x")


def _merkle_leaf(event_hash: str) -> bytes:
    # Domain separation (0x00 for leaf, 0x01 for internal node) prevents second-preimage attacks.
    return hashlib.sha3_256(b"\x00" + event_hash.encode("utf-8")).digest()


def _merkle_node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha3_256(b"\x01" + left + right).digest()


def compute_merkle_root(event_hashes: Sequence[str]) -> str:
    """Compute deterministic binary SHA3-256 Merkle root with domain separation."""
    if not event_hashes:
        return EMPTY_MERKLE_ROOT
    level = [_merkle_leaf(h) for h in event_hashes]
    while len(level) > 1:
        next_level: List[bytes] = []
        for i in range(0, len(level), 2):
            left = level[i]
            right = level[i + 1] if i + 1 < len(level) else level[i]
            next_level.append(_merkle_node(left, right))
        level = next_level
    return level[0].hex()


def build_merkle_proof(event_hashes: Sequence[str], leaf_index: int) -> List[Dict[str, str]]:
    """Generate an inclusion proof for event_hashes[leaf_index]."""
    if not event_hashes:
        raise ValueError("Cannot build Merkle proof for an empty leaf list.")
    if leaf_index < 0 or leaf_index >= len(event_hashes):
        raise IndexError(f"leaf_index {leaf_index} out of bounds for {len(event_hashes)} leaves.")

    proof: List[Dict[str, str]] = []
    level = [_merkle_leaf(h) for h in event_hashes]
    idx = leaf_index

    while len(level) > 1:
        if idx % 2 == 0:
            sibling_idx = idx + 1 if idx + 1 < len(level) else idx
            position = "right"
        else:
            sibling_idx = idx - 1
            position = "left"
        proof.append({"position": position, "hash": level[sibling_idx].hex()})

        next_level: List[bytes] = []
        for i in range(0, len(level), 2):
            left = level[i]
            right = level[i + 1] if i + 1 < len(level) else level[i]
            next_level.append(_merkle_node(left, right))
        level = next_level
        idx //= 2

    return proof


def verify_merkle_proof(event_hash: str, proof: Sequence[Dict[str, str]], expected_root: str) -> bool:
    """Verify a Merkle inclusion proof against an expected root hash."""
    current = _merkle_leaf(event_hash)
    for step in proof:
        sibling_hex = step.get("hash", "")
        position = step.get("position", "")
        try:
            sibling = bytes.fromhex(sibling_hex)
        except ValueError:
            return False
        if position == "right":
            current = _merkle_node(current, sibling)
        elif position == "left":
            current = _merkle_node(sibling, current)
        else:
            return False
    return current.hex() == expected_root
