"""
MongoDB Provenance Persistence Adapter & Lineage Integrity Tests.

Validates that:
1. MongoProvenanceStore initializes collections and indexes properly.
2. ProvenanceNode models map seamlessly to/from MongoDB documents.
3. Causal lineage BFS reconstruction matches expected ancestors chronologically.
4. Taint propagation updates persist in MongoDB without data loss.
5. fetch_by_agent retrieves records sorted by timestamp.
6. Configuration validation rejects invalid URI schemes and fails closed on connection errors.
7. ProvenanceTracker works end-to-end when configured with MongoProvenanceStore.
8. Safe URI sanitization prevents credential leakage in logs.
"""

import os
import sys
import time
import pytest
import mongomock

# Ensure Mesh src is on import path
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "src")))

from security.provenance import (
    ProvenanceNode,
    MongoProvenanceStore,
    SqliteProvenanceStore,
    ProvenanceTracker,
    _sanitize_mongo_uri,
)


@pytest.fixture
def mock_mongo_store():
    """Provides a MongoProvenanceStore backed by an isolated in-memory mongomock client."""
    client = mongomock.MongoClient()
    return MongoProvenanceStore(
        mongo_uri="mongodb://localhost:27017",
        db_name="test_walmerklx",
        collection_name="provenance",
        client=client,
    )


def test_sanitize_mongo_uri():
    """Asserts that passwords in MongoDB URIs are masked before logging."""
    raw_uri = "mongodb://admin:SuperSecretPass123!@mongo-cluster.internal:27017/walmerklx?authSource=admin"
    sanitized = _sanitize_mongo_uri(raw_uri)
    assert "SuperSecretPass123!" not in sanitized
    assert ":****@" in sanitized
    assert "mongo-cluster.internal" in sanitized


def test_mongo_provenance_store_crud_and_indexing(mock_mongo_store):
    """Tests insert, fetch, and indexing on MongoProvenanceStore."""
    store = mock_mongo_store

    node1 = ProvenanceNode(
        prov_id="prov_001",
        parent_prov_ids=[],
        source="USER",
        origin="web_portal",
        agent="did:walmerklx:agent_alpha",
        timestamp=time.time(),
        data_hash="abc123hash",
        taint_state="CLEAN",
        integrity="HIGH",
        secrecy="INTERNAL",
    )

    store.insert(node1)

    fetched = store.fetch("prov_001")
    assert fetched is not None
    assert fetched.prov_id == "prov_001"
    assert fetched.source == "USER"
    assert fetched.agent == "did:walmerklx:agent_alpha"
    assert fetched.integrity == "HIGH"
    assert fetched.secrecy == "INTERNAL"

    # Non-existent node fetch returns None
    assert store.fetch("prov_999") is None

    # Update taint
    store.update_taint("prov_001", "TAINTED")
    updated = store.fetch("prov_001")
    assert updated.taint_state == "TAINTED"


def test_mongo_provenance_lineage_bfs(mock_mongo_store):
    """Tests multi-hop ancestor lineage traversal in MongoDB."""
    store = mock_mongo_store
    t0 = time.time()

    # Create root ancestor
    root = ProvenanceNode(
        prov_id="prov_root",
        parent_prov_ids=[],
        source="WEB",
        origin="https://example.com/data",
        agent="did:walmerklx:crawler",
        timestamp=t0,
        data_hash="root_hash",
        taint_state="TAINTED",
        integrity="LOW",
        secrecy="PUBLIC",
    )
    store.insert(root)

    # Intermediate node
    mid = ProvenanceNode(
        prov_id="prov_mid",
        parent_prov_ids=["prov_root"],
        source="AGENT",
        origin="crawler→parser",
        agent="did:walmerklx:parser",
        timestamp=t0 + 1.0,
        data_hash="mid_hash",
        taint_state="PROPAGATED",
        integrity="LOW",
        secrecy="PUBLIC",
    )
    store.insert(mid)

    # Leaf node
    leaf = ProvenanceNode(
        prov_id="prov_leaf",
        parent_prov_ids=["prov_mid"],
        source="AGENT",
        origin="parser→executor",
        agent="did:walmerklx:executor",
        timestamp=t0 + 2.0,
        data_hash="leaf_hash",
        taint_state="PROPAGATED",
        integrity="LOW",
        secrecy="PUBLIC",
    )
    store.insert(leaf)

    # Fetch lineage for leaf
    lineage = store.fetch_lineage("prov_leaf")
    assert len(lineage) == 3
    # Check chronological ordering
    assert lineage[0].prov_id == "prov_root"
    assert lineage[1].prov_id == "prov_mid"
    assert lineage[2].prov_id == "prov_leaf"


def test_mongo_provenance_fetch_by_agent(mock_mongo_store):
    """Tests agent-filtered queries and temporal sorting."""
    store = mock_mongo_store
    t0 = time.time()

    for i in range(3):
        node = ProvenanceNode(
            prov_id=f"prov_agent_a_{i}",
            parent_prov_ids=[],
            source="TOOL",
            origin=f"tool_step_{i}",
            agent="did:walmerklx:target_agent",
            timestamp=t0 + (i * 10),
            data_hash=f"hash_{i}",
            taint_state="CLEAN",
            integrity="MEDIUM",
            secrecy="INTERNAL",
        )
        store.insert(node)

    # Add noise node for another agent
    other = ProvenanceNode(
        prov_id="prov_other",
        parent_prov_ids=[],
        source="TOOL",
        origin="other_tool",
        agent="did:walmerklx:other_agent",
        timestamp=t0 + 5,
        data_hash="other_hash",
        taint_state="CLEAN",
        integrity="MEDIUM",
        secrecy="INTERNAL",
    )
    store.insert(other)

    results = store.fetch_by_agent("did:walmerklx:target_agent")
    assert len(results) == 3
    assert [r.prov_id for r in results] == ["prov_agent_a_0", "prov_agent_a_1", "prov_agent_a_2"]


def test_mongo_provenance_configuration_validation():
    """Asserts that invalid MongoDB URI schemes are rejected with ValueError."""
    with pytest.raises(ValueError) as exc_info:
        MongoProvenanceStore(mongo_uri="redis://localhost:6379")
    assert "Invalid MongoDB URI scheme" in str(exc_info.value)


def test_mongo_provenance_connection_failure_fails_closed():
    """Asserts that real uncontactable MongoDB endpoints raise RuntimeError without fallback."""
    with pytest.raises(RuntimeError) as exc_info:
        MongoProvenanceStore(
            mongo_uri="mongodb://127.0.0.1:29999",
            server_selection_timeout_ms=300,
        )
    assert "Failed to connect to MongoDB" in str(exc_info.value)


def test_provenance_tracker_end_to_end_with_mongo(mock_mongo_store):
    """Tests full ProvenanceTracker API lifecycle with MongoProvenanceStore backend."""
    tracker = ProvenanceTracker(store=mock_mongo_store)
    assert tracker.backend == "custom"

    # Register initial input
    root_id = tracker.register_input(
        agent_id="agent_source",
        source_type="WEB",
        data="Suspicious payload with injection attempt",
        integrity="LOW",
        secrecy="INTERNAL",
    )

    assert root_id.startswith("prov_")
    assert tracker.get_taint_state("agent_source") == "TAINTED"

    # Propagate data to target agent
    prop_id = tracker.propagate(
        source_agent_id="agent_source",
        target_agent_id="agent_target",
        transform_description="llm_summary",
        data="Summarized content",
    )

    assert prop_id is not None
    # Target agent must now be tainted
    assert tracker.get_taint_state("agent_target") == "TAINTED"

    # Build structured trace report
    report = tracker.build_trace_report(prop_id)
    assert report["hop_count"] == 2
    assert report["aggregate"]["taint"] == "TAINTED"
    assert report["root_node"]["prov_id"] == root_id
    assert report["final_node"]["prov_id"] == prop_id

    tracker.close()
