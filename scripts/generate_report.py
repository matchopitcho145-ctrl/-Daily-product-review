from datetime import datetime, timezone
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

RSS_URL = "https://hnrss.org/frontpage"


def main() -> None:
    req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_data = resp.read()

    root = ET.fromstring(xml_data)
    items = root.findall(".//item")[:5]

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    skill_status = "present" if Path("SKILL.md").exists() else "missing"

    lines = [
        "=== DAILY RSS DIGEST ===",
        f"التاريخ: {now}",
        "المصدر: Hacker News",
        f"SKILL.md: {skill_status}",
        "",
    ]

    for i, item in enumerate(items, start=1):
        title = (item.findtext("title") or "بدون عنوان").strip()
        link = (item.findtext("link") or "").strip()
        lines.append(f"{i}. {title}")
        if link:
            lines.append(f"   {link}")

    Path("report.txt").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
