import pytest
import uuid
from unittest.mock import Mock, patch
from abbh.core.memory.pmt import PenetrationMemoryTree, NodeType, PmtNode

@pytest.fixture
def sample_pmt():
    pmt = PenetrationMemoryTree()
    # Add root if needed, but __post_init__ creates it
    root_id = pmt.root_id
    # Add some nodes
    endpoint_id = pmt.add_node("Test Endpoint", NodeType.ENDPOINT, parent_id=root_id, data={"url": "http://example.com"})
    vuln_id = pmt.add_node("SQL Injection", NodeType.VULNERABILITY, parent_id=endpoint_id, data={"payload": "1' OR '1'='1"})
    state_id = pmt.add_node("Authenticated State", NodeType.STATE, parent_id=endpoint_id, data={"auth": True})
    return pmt, [root_id, endpoint_id, vuln_id, state_id]

def test_add_node(sample_pmt):
    pmt, ids = sample_pmt
    new_id = pmt.add_node("New Node", NodeType.INTENT, parent_id=ids[1])
    assert new_id in pmt.nodes
    assert pmt.nodes[new_id].parent_id == ids[1]
    assert new_id in pmt.nodes[ids[1]].children

def test_get_path_to_root(sample_pmt):
    pmt, ids = sample_pmt
    path = pmt.get_path_to_root(ids[2])  # vuln_id
    assert len(path) == 3  # root -> endpoint -> vuln
    assert path[0].id == ids[0]
    assert path[1].label == "Test Endpoint"
    assert path[2].label == "SQL Injection"

def test_activate(sample_pmt):
    pmt, ids = sample_pmt
    # Activate on "SQL"
    activated = pmt.activate("SQL")
    assert len(activated) >= 1
    assert any(node.label == "SQL Injection" for node in activated)
    
    # Filter by type
    vuln_activated = pmt.activate("SQL", NodeType.VULNERABILITY)
    assert len(vuln_activated) == 1
    assert vuln_activated[0].node_type == NodeType.VULNERABILITY
    
    # No match
    no_match = pmt.activate("nonexistent")
    assert len(no_match) == 0

def test_serialize_deserialize(sample_pmt):
    pmt, ids = sample_pmt
    serialized = pmt.serialize()
    assert serialized['root_id'] == str(ids[0])
    assert len(serialized['nodes']) == len(ids)
    
    restored = PenetrationMemoryTree.deserialize(serialized)
    assert restored.root_id == ids[0]
    assert len(restored.nodes) == len(ids)
    # Check a child
    original_vuln = pmt.nodes[ids[2]]
    restored_vuln = restored.nodes[ids[2]]
    assert restored_vuln.label == original_vuln.label
    assert restored_vuln.node_type == original_vuln.node_type
    assert restored_vuln.data == original_vuln.data

def test_browser_state(sample_pmt):
    pmt, ids = sample_pmt
    browser_state = {"cookies": [{"name": "test"}], "local_storage": {"key": "value"}}
    node_id = pmt.add_node("Browser Node", NodeType.STATE, parent_id=ids[0], browser_state=browser_state)
    node = pmt.nodes[node_id]
    assert node.browser_state == browser_state
    # Serialize preserves it
    serialized = pmt.serialize()
    restored = PenetrationMemoryTree.deserialize(serialized)
    restored_node = restored.nodes[node_id]
    assert restored_node.browser_state == browser_state