from datetime import datetime, timezone
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

RSS_FEEDS = [
    ("Hacker News", "https://hnrss.org/frontpage"),
    ("Python Insider", "https://blog.python.org/feeds/posts/default?alt=rss"),
]

KEYWORDS = ("ai", "llm", "agent", "python", "github", "security", "tool", "release")


def fetch_items(source_name: str, url: str) -> list[tuple[str, str, str]]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
    except Exception:
        return []

    results = []
    for item in root.findall(".//item")[:15]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title:
            continue
        haystack = f"{title} {link}".lower()
        if any(k in haystack for k in KEYWORDS):
            results.append((source_name, title, link))
    return results


def main() -> None:
    collected = []
    seen_links = set()

    for name, url in RSS_FEEDS:
        for src, title, link in fetch_items(name, url):
            key = link or title
            if key in seen_links:
                continue
            seen_links.add(key)
            collected.append((src, title, link))

    top_items = collected[:8]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    skill_status = "present" if Path("SKILL.md").exists() else "missing"

    lines = [
        "=== DAILY AI & PYTHON BRIEF ===",
        f"التاريخ: {now}",
        f"SKILL.md: {skill_status}",
        f"عدد العناصر المختارة: {len(top_items)}",
        "",
    ]

    if not top_items:
        lines.append("ما كايناش عناصر مطابقة اليوم، جرّب توسيع الكلمات المفتاحية.")
    else:
        for i, (src, title, link) in enumerate(top_items, start=1):
            lines.append(f"{i}. [{src}] {title}")
            if link:
                lines.append(f"   {link}")

    Path("report.txt").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
