from datetime import datetime, timezone
from pathlib import Path
import html
import urllib.request
import xml.etree.ElementTree as ET

RSS_FEEDS = [
    ("Hacker News", "https://hnrss.org/frontpage"),
    ("Python Insider", "https://blog.python.org/feeds/posts/default?alt=rss"),
]

KEYWORDS = ("ai", "llm", "agent", "python", "github", "security", "tool", "release")

MAX_ITEMS = 8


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


def build_report(items: list[tuple[str, str, str]]) -> tuple[str, str]:
    """Build the plain-text report and its Telegram HTML version."""
    items = items[:MAX_ITEMS]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    source_count = len(RSS_FEEDS)

    if items:
        status = f"تم العثور على {len(items)} عناصر مطابقة من {source_count} مصادر"
        summary = (
            f"راجعت {source_count} مصادر واخترت {len(items)} عناصر تتعلق بالذكاء الاصطناعي "
            f"أو البايثون أو أدوات التطوير أو الأمن أو الإصدارات، مرتبة حسب ترتيب ظهورها."
        )
    else:
        status = "لا توجد عناصر مطابقة اليوم"
        summary = (
            "لم تظهر أي مقالات أو أخبار مطابقة للكلمات المفتاحية في المصادر المتاحة. "
            "يمكن توسيع الكلمات المفتاحية أو المحاولة في يوم آخر."
        )

    plain = [
        "📊 تقرير اليوم: الذكاء الاصطناعي والبايثون",
        f"التاريخ: {now}",
        "",
        f"الحالة: {status}",
        "",
        "الملخص:",
        summary,
        "",
        "أهم العناصر:",
    ]
    rich = [
        "<b>📊 تقرير اليوم: الذكاء الاصطناعي والبايثون</b>",
        f"التاريخ: {now}",
        "",
        f"<b>الحالة:</b> {html.escape(status)}",
        "",
        "<b>الملخص:</b>",
        html.escape(summary),
        "",
        "<b>أهم العناصر:</b>",
    ]

    if not items:
        plain.append("لا توجد عناصر لعرضها اليوم.")
        rich.append("لا توجد عناصر لعرضها اليوم.")
    else:
        for index, (source, title, link) in enumerate(items, start=1):
            plain.extend([f"{index}. {title}", f"المصدر: {source}"])
            if link:
                plain.append(f"الرابط: {link}")
            plain.append("")

            rich.append(f"<b>{index}. {html.escape(title)}</b>")
            rich.append(f"المصدر: {html.escape(source)}")
            if link:
                rich.append(f'<a href="{html.escape(link, quote=True)}">الرابط</a>')
            rich.append("")

    plain.append("تقرير آلي يُجمع كل صباح من مصادر مفتوحة.")
    rich.append("تقرير آلي يُجمع كل صباح من مصادر مفتوحة.")

    return "\n".join(plain).strip() + "\n", "\n".join(rich).strip()


def main() -> None:
    collected = []
    seen_links = set()

    for name, url in RSS_FEEDS:
        for source, title, link in fetch_items(name, url):
            key = link or title
            if key in seen_links:
                continue
            seen_links.add(key)
            collected.append((source, title, link))

    plain, rich = build_report(collected)

    Path("report.txt").write_text(plain, encoding="utf-8")
    Path("report_telegram.html").write_text(rich, encoding="utf-8")


if __name__ == "__main__":
    main()
