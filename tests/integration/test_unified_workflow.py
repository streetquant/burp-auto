import pytest
import asyncio
from main import scan  # Assuming main.py is in the root and runnable

@pytest.mark.asyncio
async def test_full_scan_on_vulnweb():
    """
    Runs the full, end-to-end scan on a live, vulnerable web application.
    This test passes if the entire process completes without any exceptions.
    """
    target_url = "http://testphp.vulnweb.com/"
    try:
        # We need to run the scan function in a way that its async nature is handled.
        # Since the scan function itself calls asyncio.run, we can't await it directly.
        # A simple way is to just call it. If it throws an exception, the test fails.
        # For a more robust pytest-asyncio integration, one might refactor main.py,
        # but for this test, a direct call is sufficient to check for runtime errors.
        
        # This will block until the scan is complete.
        scan(target_url)
        
        # If we reach here, it means no exceptions were thrown.
        assert True, "The scan completed without errors."

    except Exception as e:
        pytest.fail(f"The end-to-end scan failed with an exception: {e}")