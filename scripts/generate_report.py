import os
import urllib.parse
import urllib.request

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
MAX_LEN = 3800


def split_text(text: str, limit: int = MAX_LEN) -> list[str]:
    chunks, current = [], []
    size = 0
    for line in text.splitlines():
        add = len(line) + 1
        if size + add > limit and current:
            chunks.append("\n".join(current))
            current = [line]
            size = add
        else:
            current.append(line)
            size += add
    if current:
        chunks.append("\n".join(current))
    return chunks


def send_chunk(text: str) -> None:
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": text,
        "disable_web_page_preview": "true",
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        resp.read()


def main() -> None:
    with open("report.txt", encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        return
    for chunk in split_text(content):
        send_chunk(chunk)


if __name__ == "__main__":
    main()
