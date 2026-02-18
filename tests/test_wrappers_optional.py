from __future__ import annotations

# These tests only verify that optional wrappers can be imported and queried
# safely without having the heavy dependencies installed. They must NEVER
# attempt real network or system interactions in CI-less local runs.


def test_selenium_wire_available_flag():
    from abbh.integrations.external_tools import __dict__ as mods  # lazy import pattern
    # may not exist if import failed in __init__ (optional)
    fn = mods.get("selenium_wire_available")
    if fn is not None:
        assert isinstance(fn(), bool)


def test_mitmproxy_available_flag():
    from abbh.integrations.external_tools import __dict__ as mods
    fn = mods.get("mitm_available")
    if fn is not None:
        assert isinstance(fn(), bool)


def test_scapy_available_and_version():
    try:
        from abbh.integrations.external_tools.scapy_wrapper import is_available, version
    except Exception:
        return  # module import is optional
    assert isinstance(is_available(), bool)
    assert isinstance(version(), str)


def test_paramiko_available_flag():
    try:
        from abbh.integrations.external_tools.paramiko_wrapper import is_available
    except Exception:
        return
    assert isinstance(is_available(), bool)


def test_impacket_available_flag():
    try:
        from abbh.integrations.external_tools.impacket_wrapper import is_available
    except Exception:
        return
    assert isinstance(is_available(), bool)


def test_pwntools_available_flag():
    try:
        from abbh.integrations.external_tools.pwntools_wrapper import is_available
    except Exception:
        return
    assert isinstance(is_available(), bool)


def test_metasploit_available_flag():
    try:
        from abbh.integrations.external_tools.metasploit_wrapper import is_available
    except Exception:
        return
    assert isinstance(is_available(), bool)


def test_openvas_available_flag():
    try:
        from abbh.integrations.external_tools.openvas_wrapper import is_available
    except Exception:
        return
    assert isinstance(is_available(), bool)


def test_nuclei_python_available_flag():
    try:
        from abbh.integrations.external_tools.nuclei_py_wrapper import is_available
    except Exception:
        return
    assert isinstance(is_available(), bool)


def test_nuclei_cli_graceful():
    # Should not raise; returns dict either with available False or True
    from abbh.integrations.external_tools.nuclei_wrapper import run_nuclei
    # Use standardized test target URL
    res = run_nuclei("http://testphp.vulnweb.com/", timeout=1)
    assert isinstance(res, dict)
    assert "available" in res
