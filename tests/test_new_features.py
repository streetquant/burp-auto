"""
Tests for the new features implemented in the enhancement plan.
"""

import asyncio
import unittest
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from abbh.analyzers.flow_mapper import FlowMapper
from abbh.repeater.repeater import Repeater
from abbh.analyzers.browser_analyzer import BrowserAnalyzer
from abbh.recon.port_scanner import PortScanner
from abbh.recon.csp_evaluator import CSPEvaluator
from abbh.agents.recon.hakrawler_features import HakrawlerFeatures
from abbh.integrations.external_tools.wappalyzer_wrapper import WappalyzerWrapper
from abbh.analyzers.tech_analyzer import TechAnalyzer
from abbh.supply_chain.supply_chain_analyzer import SupplyChainSecurityAnalyzer
from abbh.analyzers.logic_mapper import LogicMapper
from abbh.analyzers.js_analyzer import JSAnalyzer
from abbh.intercept.traffic_store import TrafficStore


class TestNewFeatures(unittest.TestCase):
    """
    Test case for the new features.
    """

    def test_flow_mapper(self):
        """
        Test the FlowMapper.
        """
        flow_mapper = FlowMapper()
        self.assertIsNotNone(flow_mapper)

    def test_repeater(self):
        """
        Test the Repeater.
        """
        traffic_store = MagicMock(spec=TrafficStore)
        repeater = Repeater(traffic_store)
        self.assertIsNotNone(repeater)

    def test_browser_analyzer(self):
        """
        Test the BrowserAnalyzer.
        """
        analyzer = BrowserAnalyzer("<html></html>", "http://example.com")
        self.assertIsNotNone(analyzer)

    def test_port_scanner(self):
        """
        Test the PortScanner.
        """
        scanner = PortScanner("localhost")
        self.assertIsNotNone(scanner)

    def test_csp_evaluator(self):
        """
        Test the CSPEvaluator.
        """
        evaluator = CSPEvaluator("default-src 'self'")
        self.assertIsNotNone(evaluator)

    def test_hakrawler_features(self):
        """
        Test the HakrawlerFeatures.
        """
        hakrawler = HakrawlerFeatures()
        self.assertIsNotNone(hakrawler)

    def test_wappalyzer_wrapper(self):
        """
        Test the WappalyzerWrapper.
        """
        with patch('Wappalyzer.Wappalyzer', return_value=MagicMock()):
            wrapper = WappalyzerWrapper()
            self.assertIsNotNone(wrapper)

    def test_tech_analyzer(self):
        """
        Test the TechAnalyzer.
        """
        analyzer = TechAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_supply_chain_analyzer(self):
        """
        Test the SupplyChainSecurityAnalyzer.
        """
        analyzer = SupplyChainSecurityAnalyzer({})
        self.assertIsNotNone(analyzer)

    def test_logic_mapper(self):
        """
        Test the LogicMapper.
        """
        mapper = LogicMapper()
        self.assertIsNotNone(mapper)

    def test_js_analyzer(self):
        """
        Test the JSAnalyzer.
        """
        analyzer = JSAnalyzer("var a = 1;")
        self.assertIsNotNone(analyzer)


if __name__ == "__main__":
    unittest.main()