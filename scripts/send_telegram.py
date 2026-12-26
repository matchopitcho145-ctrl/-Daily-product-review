import os
import re
import urllib.parse
import urllib.request

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
MAX_LEN = 3800
HTML_FILE = "report_telegram.html"


def _split_words(text: str, limit: int) -> list[str]:
    words = text.split(" ")
    chunks, current, size = [], [], 0
    for word in words:
        if current and size + len(word) + 1 > limit:
            chunks.append(" ".join(current))
            current, size = [], 0
        current.append(word)
        size += len(word) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks


def split_messages(text: str, limit: int = MAX_LEN) -> list[tuple[str, str | None]]:
    """Split the report into Telegram-sized messages.

    The generator writes every tag on a single line, so splitting at line
    boundaries never cuts a tag. An over-long single line is split by words
    and sent without formatting.
    """
    units: list[tuple[str, str | None]] = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if len(line) <= limit:
            units.append((line, "HTML"))
            continue
        plain = re.sub(r"</?[^>]+>", "", line)
        for chunk in _split_words(plain, limit):
            units.append((chunk, None))

    messages: list[tuple[str, str | None]] = []
    current: list[tuple[str, str | None]] = []
    size = 0
    mode: str | None = None
    for text_part, parse_mode in units:
        if current and (parse_mode != mode or size + len(text_part) + 1 > limit):
            messages.append(("\n".join(part for part, _ in current), mode))
            current, size, mode = [], 0, None
        current.append((text_part, parse_mode))
        size += len(text_part) + 1
        mode = parse_mode
    if current:
        messages.append(("\n".join(part for part, _ in current), mode))
    return messages


def send_chunk(text: str, parse_mode: str | None) -> None:
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "disable_web_page_preview": "true",
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    req = urllib.request.Request(
        url, data=urllib.parse.urlencode(payload).encode("utf-8"), method="POST"
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        resp.read()


def main() -> None:
    with open(HTML_FILE, encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        return
    for text, parse_mode in split_messages(content):
        send_chunk(text, parse_mode)


if __name__ == "__main__":
    main()
