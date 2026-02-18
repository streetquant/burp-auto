from __future__ import annotations
import asyncio

from abbh.core.config import load_config
from abbh.core.storage.evidence_store import EvidenceStore

from abbh.agents.tactical.web.cors_misconfig import CORSTester
from abbh.agents.tactical.web.open_redirect import OpenRedirectTester
from abbh.agents.tactical.web.ssti import SSTITester
from abbh.agents.tactical.web.crlf_injection import CRLFInjectionTester
from abbh.agents.tactical.web.graphql_introspection import GraphQLIntrospectionAgent
from abbh.agents.support.race_condition import RaceConditionTester
from abbh.agents.strategic.cryptography_agent import CryptographyAgent
from abbh.agents.support.rate_limit_agent import RateLimitAgent
from abbh.agents.tactical.client_side.csp_bypass_agent import CSPBypassAgent
from abbh.agents.tactical.web.waf_bypass_agent import WAFBypassAgent
from abbh.agents.specialized.xxe_testing import XXEAgent
from abbh.agents.specialized.deserialization import DeserializationAgent
from abbh.agents.specialized.file_upload import FileUploadAgent


def _cfg():
    return load_config("config/default.yaml")


def _evidence(cfg):
    return EvidenceStore(cfg, None)


async def _run(agent):
    return await agent.run() if hasattr(agent, "run") else 0


def test_smoke_agents():
    cfg = _cfg()
    ev = _evidence(cfg)

    async def orchestrate():
        # Strategic/safe
        await CryptographyAgent(cfg, ev).run()
        await RateLimitAgent(cfg, ev).run()
        await CSPBypassAgent(cfg, ev).run()
        await WAFBypassAgent(cfg, ev).run()
        await XXEAgent(cfg, ev).run()
        await DeserializationAgent(cfg, ev).run()
        await FileUploadAgent(cfg, ev).run()
        # Tactical (just instantiate to ensure import works; skip active network in smoke)
        RaceConditionTester(cfg, ev)
        CORSTester(cfg, ev)
        OpenRedirectTester(cfg, ev)
        SSTITester(cfg, ev)
        CRLFInjectionTester(cfg, ev)
        GraphQLIntrospectionAgent(cfg, ev)

    asyncio.run(orchestrate())
    assert True
