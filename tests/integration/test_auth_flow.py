import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path

from abbh.core.config import load_config
from abbh.core.browser.crawler import IntelligentCrawler
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.security.rate_limiter import AdaptiveRateLimiter
from abbh.core.storage.evidence_store import EvidenceStore

@pytest.fixture
def config():
    config = load_config('config/default.yaml')
    config.data['auth'] = {
        'basic': {'username': 'testuser', 'password': 'testpass'},
        'form': {'login_url': 'http://test.com/login', 'username': 'formuser', 'password': 'formpass'}
    }
    config.data['output']['directory'] = str(Path.cwd() / 'tests' / 'temp_output')
    return config

@pytest.fixture
def mock_evidence():
    return Mock(spec=EvidenceStore)

@pytest.fixture
def mock_rate_limiter():
    return Mock(spec=AdaptiveRateLimiter)

@pytest.mark.asyncio
async def test_basic_auth_propagation_in_crawler(config, mock_evidence, mock_rate_limiter):
    """Test Basic Auth header propagation in IntelligentCrawler requests."""
    with patch('abbh.core.browser.playwright_manager.PlaywrightManager') as mock_pw:
        mock_context = AsyncMock()
        mock_page = Mock()
        mock_page.request.post = AsyncMock()
        mock_context.new_page.return_value.__aenter__.return_value = mock_page
        mock_pw.return_value.__aenter__.return_value = mock_context

        crawler = IntelligentCrawler(config)
        crawler.rate_limiter = mock_rate_limiter
        crawler.evidence = mock_evidence

        await crawler.crawl(mock_context, 'http://test.com', max_pages=1)

        # Verify Basic Auth header was added to requests
        expected_auth = add_basic_auth_header('http://test.com', config.data['auth']['basic'])
        mock_page.request.post.assert_called_with(
            'http://test.com',
            headers=AsyncMock(assert_called_with=mock.ANY, headers=expected_auth)
        )

@pytest.mark.asyncio
async def test_form_login_cookie_sharing(config, mock_evidence, mock_rate_limiter):
    """Test form-based login in crawler and cookie sharing across requests."""
    with patch('abbh.core.browser.playwright_manager.PlaywrightManager') as mock_pw:
        mock_context = AsyncMock()
        mock_page = Mock()
        mock_page.goto = AsyncMock()
        mock_page.fill = AsyncMock()
        mock_page.click = AsyncMock()
        mock_page.context.cookies = AsyncMock(return_value=[{'name': 'session', 'value': 'abc123'}])
        mock_context.new_page.return_value.__aenter__.return_value = mock_page
        mock_pw.return_value.__aenter__.return_value = mock_context

        crawler = IntelligentCrawler(config)
        crawler.rate_limiter = mock_rate_limiter
        crawler.evidence = mock_evidence

        success = await crawler.login(
            mock_context,
            config.data['auth']['form']['login_url'],
            config.data['auth']['form']['username'],
            config.data['auth']['form']['password']
        )

        assert success is True
        mock_page.fill.assert_any_call('#username', 'formuser')
        mock_page.fill.assert_any_call('#password', 'formpass')
        mock_page.click.assert_called_with('button[type="submit"]')

        # Verify cookies are set after login
        cookies = mock_page.context.cookies()
        assert cookies.call_args[0][0] == []  # All pages
        assert any('session' in c for c in cookies.return_value)

        # Test cookie sharing in subsequent crawl
        await crawler.crawl(mock_context, 'http://test.com/dashboard', max_pages=1)
        # Mock request should include cookies
        mock_page.request.post.assert_called_with(
            'http://test.com/dashboard',
            headers=AsyncMock(),
            # Cookies would be automatically handled by Playwright context
        )