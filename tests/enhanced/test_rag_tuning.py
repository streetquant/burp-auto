import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from pathlib import Path
import json
import faiss
import numpy as np

from abbh.core.config import load_config
from abbh.learning.rag_system import RAGSystem, PentestingCorpusLoader
from abbh.core.policy.llm_policy import LLMPolicyController
from abbh.integrations.llm.gemini_client import GeminiClient


@pytest.fixture
def mock_config():
    config = load_config("config/default.yaml")
    config.data["learning"]["rag"]["enabled"] = True
    config.data["learning"]["rag"]["corpus_path"] = ["test.pdf", "test.jsonl"]
    config.data["gemini"]["seed"] = 42
    return config


@pytest.fixture
def mock_db():
    return MagicMock()


@pytest.mark.asyncio
async def test_pentesting_corpus_loader(mock_config):
    with patch("builtins.open") as mock_file:
        mock_file.return_value.__enter__.return_value = MagicMock()
        mock_handle = mock_file.return_value.__enter__.return_value
        mock_handle.readlines.return_value = ['{"id": "CVE-TEST", "description": "Test CVE", "severity": "high", "type": "sqli", "affected_components": [], "ethical_notes": "Detection"}']

        loader = PentestingCorpusLoader(mock_config)
        corpus = loader.load_corpus(["test.jsonl"])

        assert len(corpus) > 0
        assert "CVE-TEST" in corpus[0]["text"]
        assert "Test CVE" in corpus[0]["text"]


@pytest.mark.asyncio
async def test_rag_system_build_index(mock_config, mock_db):
    with patch("abbh.learning.rag_system.PentestingCorpusLoader") as mock_loader, \
         patch.object(GeminiClient, "embed", new_callable=AsyncMock) as mock_embed, \
         patch.object(RAGSystem, "_load_index"):
        mock_loader_instance = MagicMock()
        mock_loader.return_value = mock_loader_instance
        mock_loader_instance.load_corpus.return_value = [
            {"text": "Test doc", "meta": {"source": "test"}}
        ]
        mock_embed.return_value = np.zeros(768, dtype=np.float32)

        rag = RAGSystem(mock_config, mock_db)
        await rag.build_index()

        assert len(rag.metadata) == 1


@pytest.mark.asyncio
async def test_retrieve_ethical_filtering(mock_config, mock_db):
    with patch.object(RAGSystem, "_load_index"), \
         patch.object(GeminiClient, "embed", new_callable=AsyncMock) as mock_embed, \
         patch.object(LLMPolicyController, "decide", new_callable=AsyncMock) as mock_decide:
        mock_embed.return_value = np.zeros(768, dtype=np.float32)
        mock_decide.return_value = {"allow": True}

        rag = RAGSystem(mock_config, mock_db)
        rag.metadata = [{"text": "Safe text", "source": "safe"}]
        rag.index = faiss.IndexFlatIP(768)
        emb = np.zeros(768, dtype=np.float32)
        faiss.normalize_L2(emb.reshape(1, -1))
        rag.index.add(emb)

        docs = await rag.retrieve_relevant_docs("test", top_k=1)
        assert len(docs) == 1


@pytest.mark.asyncio
async def test_seeded_augment(mock_config, mock_db):
    with patch.object(RAGSystem, "_load_index"), \
         patch.object(GeminiClient, "embed", new_callable=AsyncMock), \
         patch.object(GeminiClient, "generate_text", new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = "Augmented hypothesis"

        rag = RAGSystem(mock_config, mock_db)
        augmented = await rag.retrieve_and_augment("test query")
        assert "Augmented hypothesis" in augmented


@pytest.mark.asyncio
async def test_integration_master_planner(mock_config, mock_db):
    from abbh.agents.strategic.master_attack_planner import MasterAttackPlanner
    from abbh.core.storage.evidence_store import EvidenceStore
    mock_es = MagicMock(spec=EvidenceStore)

    with patch.object(RAGSystem, "_load_index"), \
         patch.object(RAGSystem, "retrieve_and_augment", new_callable=AsyncMock) as mock_rag, \
         patch.object(GeminiClient, "generate_text", new_callable=AsyncMock), \
         patch.object(EvidenceStore, "get_findings_by_category", return_value=[]):
        mock_rag.return_value = "Test RAG"

        rag = RAGSystem(mock_config, mock_db)
        planner = MasterAttackPlanner(mock_config, mock_es)
        planner.rag = rag

        await planner.run()

        mock_rag.assert_called()


@pytest.mark.asyncio
async def test_benchmark_rag_query(mock_config):
    from abbh.benchmarking.suite import BenchmarkSuite

    with patch.object(RAGSystem, "_load_index"), \
         patch.object(RAGSystem, "retrieve_and_augment", new_callable=AsyncMock) as mock_rag:
        mock_rag.return_value = "Test guidance"

        bs = BenchmarkSuite()
        bs.rag = RAGSystem(mock_config)
        bs.load_autopen_tasks = AsyncMock(return_value=[MagicMock(id="AC0")])

        tasks = await bs.load_autopen_tasks(["AC0"])
        assert len(tasks) == 1

        mock_rag.assert_called()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])