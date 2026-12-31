"""Unit tests for audit cryptographic hashing/Merkle trees and WASM sandbox restrictions."""

from __future__ import annotations

import os

import pytest

from audit.merkle import (
    GENESIS_PREV_HASH,
    build_merkle_proof,
    canonical_json_bytes,
    compute_chain_hash,
    compute_merkle_root,
    sha3_256_hex,
    verify_merkle_proof,
    xor_hex_hashes,
)
from wasm_sandbox.runner import WasmSandbox

pytestmark = pytest.mark.unit

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WASM_DIR = os.path.join(REPO_ROOT, "walmerklx-tool-gateway", "wasm_modules")


def test_canonical_json_chain_hash_and_xor_dag():
    a = canonical_json_bytes({"b": 2, "a": 1})
    b = canonical_json_bytes({"a": 1, "b": 2})
    assert a == b

    h1 = compute_chain_hash(GENESIS_PREV_HASH, {"seq": 1, "event": "START"})
    h2 = compute_chain_hash(h1, {"seq": 2, "event": "END"})
    assert h1 != h2
    assert len(h1) == 64

    # Modifying payload changes hash deterministically
    h1_tampered = compute_chain_hash(GENESIS_PREV_HASH, {"seq": 1, "event": "TAMPERED"})
    assert h1_tampered != h1

    # XOR is order-independent (commutative)
    assert xor_hex_hashes([h1, h2]) == xor_hex_hashes([h2, h1])
    assert xor_hex_hashes([]) == GENESIS_PREV_HASH


def test_merkle_root_and_inclusion_proof_verification():
    leaves = [sha3_256_hex(f"evt-{i}".encode("utf-8")) for i in range(5)]
    root = compute_merkle_root(leaves)
    assert len(root) == 64

    for idx, leaf in enumerate(leaves):
        proof = build_merkle_proof(leaves, idx)
        assert verify_merkle_proof(leaf, proof, root) is True
        assert verify_merkle_proof(sha3_256_hex(b"forged"), proof, root) is False

    # Invalid proof position fails closed
    bad_proof = [{"position": "invalid", "hash": leaves[0]}]
    assert verify_merkle_proof(leaves[0], bad_proof, root) is False


def test_wasm_sandbox_executes_benign_and_traps_infinite_loop():
    benign_path = os.path.join(WASM_DIR, "benign_math.wasm")
    loop_path = os.path.join(WASM_DIR, "infinite_loop.wasm")
    assert os.path.exists(benign_path)
    assert os.path.exists(loop_path)

    sandbox = WasmSandbox(memory_limit_bytes=4 * 1024 * 1024)

    ok = sandbox.execute_tool(benign_path, "add", [7, 35], timeout_seconds=0.5)
    assert ok["success"] is True
    assert ok["result"] == 42
    assert ok["status"] == "complete"

    # Missing export fails closed
    missing = sandbox.execute_tool(benign_path, "nonexistent_fn", [], timeout_seconds=0.2)
    assert missing["success"] is False
    assert missing["status"] == "terminated"

    # Infinite loop MUST be terminated by epoch interruption timeout
    trapped = sandbox.execute_tool(loop_path, "run_loop", [], timeout_seconds=0.1)
    assert trapped["success"] is False
    assert trapped["status"] == "terminated"
    assert trapped["termination_reason"] is not None

    # Clean state recovery discards corrupted store
    rec = sandbox.recover_clean_state()
    assert "recovered" in rec["status"].lower()
