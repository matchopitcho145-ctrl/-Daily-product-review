import os
import urllib.parse
import urllib.request

token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]

with open("report.txt", encoding="utf-8") as f:
    text = f.read()

url = f"https://api.telegram.org/bot{token}/sendMessage"
payload = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
req = urllib.request.Request(url, data=payload)

with urllib.request.urlopen(req, timeout=30) as resp:
    if resp.status != 200:
        raise RuntimeError(f"Telegram API failed with status {resp.status}")
