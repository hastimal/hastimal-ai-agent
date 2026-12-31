from hastimal_agent.mcp_server import build_transport_security


def test_transport_security_keeps_dns_rebinding_protection_enabled() -> None:
    cfg = build_transport_security()
    assert cfg.enable_dns_rebinding_protection is True
    assert "hastimal-ai-agent-952420409627.us-central1.run.app" in cfg.allowed_hosts
    assert "127.0.0.1:*" in cfg.allowed_hosts
    assert "localhost:*" in cfg.allowed_hosts


def test_transport_security_respects_env_override(monkeypatch) -> None:
    monkeypatch.setenv("MCP_ALLOWED_HOSTS", "example.com,localhost:*")
    cfg = build_transport_security()
    assert cfg.enable_dns_rebinding_protection is True
    assert cfg.allowed_hosts == ["example.com", "localhost:*"]
