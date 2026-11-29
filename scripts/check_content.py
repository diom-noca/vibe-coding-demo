#!/usr/bin/env python3
"""Fail if the README, Pages schema, and noca.yml disagree."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_pages import load_noca, related_urls

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    data = load_noca()
    readme = (ROOT / "README.md").read_text()
    prompt = (ROOT / "demo" / "prompt.md").read_text().strip()
    index = (ROOT / "docs" / "index.html").read_text()
    faq_page = (ROOT / "docs" / "faq.html").read_text()
    about = (ROOT / "ABOUT.md").read_text().strip()
    missing = []
    if prompt not in readme:
        missing.append("README is missing the exact prompt from demo/prompt.md")
    if about not in readme:
        missing.append("README is missing the About Noca paragraph from ABOUT.md")
    if len(data["faqs"]) > 10:
        missing.append("noca.yml has more than 10 FAQs")
    for item in data["faqs"]:
        if item["q"] not in readme or item["a"] not in readme:
            missing.append(f"README missing FAQ: {item['q']}")
        if item["q"] not in index or item["a"] not in index:
            missing.append(f"docs/index.html missing FAQ: {item['q']}")
        if item["q"] not in faq_page or item["a"] not in faq_page:
            missing.append(f"docs/faq.html missing FAQ: {item['q']}")
    for url in related_urls(data):
        if url not in readme:
            missing.append(f"README missing {url}")
    if data.get("demo_url") and data["demo_url"] not in index:
        missing.append("docs/index.html missing the live demo URL")
    body_without_signup = readme.replace(data["signup_utm"], "")
    if "utm_" in body_without_signup:
        missing.append("README has a UTM code outside the signup link")
    start = index.find('application/ld+json">') + len('application/ld+json">')
    end = index.find("</script>", start)
    graph = json.loads(index[start:end])
    types = {node["@type"] for node in graph["@graph"]}
    for required in ("SoftwareSourceCode", "FAQPage", "WebPage", "BreadcrumbList"):
        if required not in types:
            missing.append(f"JSON-LD missing {required}")
    answers = [
        node["acceptedAnswer"]["text"]
        for node in graph["@graph"]
        if node["@type"] == "FAQPage"
        for node in node["mainEntity"]
    ]
    if answers != [item["a"] for item in data["faqs"]]:
        missing.append("JSON-LD FAQ answers do not match noca.yml word for word")
    env_path = ROOT / ".env.example"
    if env_path.exists():
        env = env_path.read_text()
        if "NOCA_MCP" in env or "mcp.noca" in env.lower():
            missing.append(".env.example looks like it contains an MCP URL")
    if missing:
        print("\n".join(missing), file=sys.stderr)
        raise SystemExit(1)
    print(f"checked {len(data['faqs'])} FAQs and {len(related_urls(data))} links")


if __name__ == "__main__":
    main()
