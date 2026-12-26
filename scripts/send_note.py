import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

QUESTIONS = [
    "ما مفهوم برمجي فهمتَه هذا الأسبوع؟",
    "ما خطوة صغيرة في كودك تريد تحسينها اليوم؟",
    "ما فكرة جديدة تريد تجربتها هذا الأسبوع؟",
    "ما المشكلة الصغيرة التي تريد حلها؟",
    "ما عنصر تصميم أعجبك ولماذا؟",
    "ما كتاب أو مقال تقرأه حاليًا؟",
    "ما شيء تريد مراجعته أو تحسينه؟",
]


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID", file=sys.stderr)
        raise SystemExit(1)

    index = datetime.now(timezone.utc).timetuple().tm_yday % len(QUESTIONS)
    text = f"📌 تذكير يومي\n\n{QUESTIONS[index]}\n\nأرسل ردك إن أردت."

    payload = urllib.parse.urlencode(
        {"chat_id": chat_id, "text": text, "disable_web_page_preview": "true"}
    ).encode()
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        response.read()


if __name__ == "__main__":
    main()
