#!/usr/bin/env python3
"""Validate CiteGuild plugin packaging without third-party dependencies."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def main() -> None:
    paths = [
        ROOT / ".agents/plugins/marketplace.json",
        ROOT / ".claude-plugin/marketplace.json",
        ROOT / "plugins/citeguild/.codex-plugin/plugin.json",
        ROOT / "plugins/citeguild/.claude-plugin/plugin.json",
        ROOT / "plugins/citeguild/.codex-mcp.json",
        ROOT / "plugins/citeguild/.mcp.json",
    ]
    documents = {path: load_json(path) for path in paths}

    codex_marketplace = documents[paths[0]]
    claude_marketplace = documents[paths[1]]
    codex_plugin = documents[paths[2]]
    claude_plugin = documents[paths[3]]
    codex_mcp_config = documents[paths[4]]
    claude_mcp_config = documents[paths[5]]

    assert codex_marketplace["name"] == "citeguild-skills"
    assert claude_marketplace["name"] == "citeguild-skills"
    assert codex_plugin["name"] == claude_plugin["name"] == "citeguild"
    assert codex_plugin["version"] == claude_plugin["version"]
    assert claude_marketplace["plugins"][0]["version"] == claude_plugin["version"]
    assert codex_marketplace["plugins"][0]["source"]["path"] == "./plugins/citeguild"
    assert claude_marketplace["plugins"][0]["source"] == "./plugins/citeguild"
    assert codex_plugin["mcpServers"] == "./.codex-mcp.json"
    assert claude_plugin["mcpServers"] == "./.mcp.json"
    assert codex_mcp_config["mcpServers"]["citeguild"] == {
        "type": "http",
        "url": "https://citeguild.com/mcp/",
        "bearer_token_env_var": "CITEGUILD_API_KEY",
    }
    assert claude_mcp_config["mcpServers"]["citeguild"] == {
        "type": "http",
        "url": "https://citeguild.com/mcp/",
    }

    for manifest in (codex_plugin, claude_plugin, claude_marketplace["plugins"][0]):
        assert manifest["homepage"] == "https://citeguild.com"
    assert codex_plugin["interface"]["websiteURL"] == "https://citeguild.com"
    assert codex_plugin["interface"]["privacyPolicyURL"] == "https://citeguild.com/privacy-policy"
    assert codex_plugin["interface"]["termsOfServiceURL"] == "https://citeguild.com/terms-of-service"

    logo = ROOT / "plugins/citeguild/assets/citeguild-logo.svg"
    assert codex_plugin["interface"]["composerIcon"] == "./assets/citeguild-logo.svg"
    assert codex_plugin["interface"]["logo"] == "./assets/citeguild-logo.svg"
    assert logo.is_file()

    skill = ROOT / "plugins/citeguild/skills/find-editorial-citations/SKILL.md"
    skill_text = skill.read_text(encoding="utf-8")
    assert skill_text.startswith("---\nname: find-editorial-citations\n")
    assert "TODO" not in skill_text
    assert "Never promise a backlink" in skill_text
    assert "citeguild search --json" in skill_text
    assert "POST https://citeguild.com/api/v1/search" in skill_text
    assert "search_member_articles" in skill_text

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    for text in (skill_text, readme_text):
        assert "Membership is free and in early access" in text
        assert "https://citeguild.com/waitlist" in text
        assert "invitation" not in text.lower()
        assert "https://citeguild.com/AGENTS.md" in text
        assert "https://citeguild.com/pricing" in text
        assert "https://citeguild.lvtd.dev" not in text
        assert "active subscription is required" not in text
    assert "`403` with `account_inactive`" in skill_text
    assert "`subscription_required`" not in skill_text

    print("Validated CiteGuild plugin manifests, marketplace paths, logo, MCP configs, and skill.")


if __name__ == "__main__":
    main()
