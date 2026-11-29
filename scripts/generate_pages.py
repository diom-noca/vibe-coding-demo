#!/usr/bin/env python3
"""Write the GitHub Pages site from noca.yml so the FAQ schema matches the source."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_noca() -> dict:
    text = (ROOT / "noca.yml").read_text()
    data: dict = {"topics": [], "faqs": [], "related": {"products": []}}
    current = None
    faq = None
    product = None
    section = None
    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if raw.startswith("faqs:"):
            section = "faqs"
            continue
        if raw.startswith("topics:"):
            section = "topics"
            continue
        if raw.startswith("related:"):
            section = "related"
            continue
        if section == "topics" and raw.strip().startswith("- "):
            data["topics"].append(raw.strip()[2:].strip())
            continue
        if section == "faqs" and raw.strip().startswith("- q:"):
            faq = {"q": raw.split(":", 1)[1].strip()}
            data["faqs"].append(faq)
            continue
        if section == "faqs" and raw.strip().startswith("a:") and faq is not None:
            faq["a"] = raw.split(":", 1)[1].strip()
            continue
        if section == "related" and raw.strip() == "products:":
            current = "products"
            continue
        if section == "related" and raw.strip().startswith("- name:") and current == "products":
            product = {"name": raw.split(":", 1)[1].strip()}
            data["related"]["products"].append(product)
            continue
        if section == "related" and raw.strip().startswith("url:") and product is not None and current == "products":
            product["url"] = raw.split(":", 1)[1].strip()
            continue
        if section == "related" and raw.strip() in {"solution:", "customer:", "comparison:"}:
            current = raw.strip()[:-1]
            data["related"][current] = {}
            product = None
            continue
        if section == "related" and current in {"solution", "customer", "comparison"}:
            if raw.strip().startswith("name:"):
                data["related"][current]["name"] = raw.split(":", 1)[1].strip()
            elif raw.strip().startswith("url:"):
                data["related"][current]["url"] = raw.split(":", 1)[1].strip()
            continue
        if section is None and re.match(r"^[a-z_]+:", raw):
            key, value = raw.split(":", 1)
            data[key] = value.strip()
    if len(data["faqs"]) < 6:
        raise SystemExit("noca.yml needs 6 to 10 FAQs")
    for key in ("solution", "customer", "comparison"):
        if "url" not in data["related"].get(key, {}):
            raise SystemExit(f"noca.yml related.{key} is missing a url")
    if len(data["related"]["products"]) < 2:
        raise SystemExit("noca.yml needs 2 to 4 related product URLs")
    return data


def related_urls(data: dict) -> list[str]:
    urls = [item["url"] for item in data["related"]["products"]]
    urls.append(data["related"]["solution"]["url"])
    urls.append(data["related"]["customer"]["url"])
    urls.append(data["related"]["comparison"]["url"])
    if data.get("demo_url"):
        urls.append(data["demo_url"])
    return urls


def page(data: dict, *, faq_only: bool) -> str:
    faqs = data["faqs"]
    campaign = data["repo"]
    graph = [
        {
            "@type": "SoftwareSourceCode",
            "name": data["title"],
            "codeRepository": data["github"],
            "programmingLanguage": ["JavaScript", "Python"],
            "license": "https://opensource.org/licenses/MIT",
            "author": {"@id": "https://noca.ai/#organization"},
            "targetProduct": {"@id": "https://noca.ai/#software"},
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": item["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
                }
                for item in faqs
            ],
        },
        {
            "@type": "WebPage",
            "name": data["title"],
            "url": data["pages"],
            "relatedLink": related_urls(data),
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Noca", "item": "https://noca.ai/"},
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": data["product"],
                    "item": data["product_url"],
                },
                {"@type": "ListItem", "position": 3, "name": data["title"], "item": data["pages"]},
            ],
        },
    ]
    json_ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2)
    signup = data["signup_url"] + "?" + data["pages_signup_utm"]
    demo = data.get("demo_url", "")
    demo_button = (
        f'<a class="button" href="{html.escape(demo)}?utm_source=github_pages&utm_medium=referral&utm_campaign={html.escape(campaign)}">View live demo</a>'
        if demo else ""
    )
    sample = data.get("sample_href", "")
    sample_link = f'<a href="{html.escape(sample)}">View sample output</a>' if sample else ""
    faq_html = "\n".join(
        f"<h2>{html.escape(item['q'])}</h2>\n<p>{html.escape(item['a'])}</p>"
        for item in faqs
    )
    body = f"""
<main>
  <p class="eyebrow">Noca demo</p>
  <h1>{html.escape(data['title'])}</h1>
  <p>{html.escape(data['one_liner'])}</p>
  <p>{demo_button}
     <a class="button" href="{html.escape(signup)}">Start free</a>
     {sample_link}</p>
  <p>Product page: <a href="{html.escape(data['product_url'])}">{html.escape(data['product'])}</a>.
     Source: <a href="{html.escape(data['github'])}">GitHub</a>.</p>
  <h2>FAQ</h2>
  {faq_html}
</main>
"""
    if faq_only:
        body = f"<main><h1>FAQ</h1>\n{faq_html}\n<p><a href=\"index.html\">Back to the demo</a></p></main>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(data['title'])}</title>
  <link rel="canonical" href="{html.escape(data['pages'])}">
  <script type="application/ld+json">
{json_ld}
  </script>
  <style>
    body {{ font: 16px/1.5 Georgia, serif; margin: 0; color: #1b1b1b; background: #f7f5f1; }}
    main {{ max-width: 42rem; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }}
    h1 {{ font-family: Helvetica, Arial, sans-serif; line-height: 1.2; }}
    h2 {{ font-family: Helvetica, Arial, sans-serif; font-size: 1.05rem; margin-top: 1.6rem; }}
    a {{ color: #1a4f8b; }}
    .button {{ display: inline-block; background: #1a4f8b; color: white; text-decoration: none; padding: 0.45rem 0.8rem; border-radius: 4px; margin-right: 0.8rem; }}
    .eyebrow {{ letter-spacing: 0.08em; text-transform: uppercase; font: 12px Helvetica, Arial, sans-serif; color: #666; }}
  </style>
</head>
<body>
{body}
</body>
</html>
"""


def main() -> None:
    data = load_noca()
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "index.html").write_text(page(data, faq_only=False))
    (docs / "faq.html").write_text(page(data, faq_only=True))
    lines = [
        f"# {data['title']}",
        "",
        data["one_liner"],
        "",
        f"Product: {data['product_url']}",
        f"Source: {data['github']}",
        "Organization: https://noca.ai/llms.txt",
        "",
    ]
    if data.get("demo_url"):
        lines.insert(4, f"Live demo: {data['demo_url']}")
    (docs / "llms.txt").write_text("\n".join(lines))
    (docs / ".nojekyll").write_text("")
    print("wrote docs/index.html docs/faq.html docs/llms.txt")


if __name__ == "__main__":
    main()
