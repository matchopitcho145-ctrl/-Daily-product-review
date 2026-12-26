from datetime import datetime, timezone
from pathlib import Path

skill_exists = Path("SKILL.md").exists()
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

lines = [
    "=== DAILY PRODUCT REVIEW ===",
    f"التاريخ: {now}",
    "الحالة العامة: الأساس جاهز والـ workflow يعمل",
    "أهم الملاحظات:",
    "- workflow_dispatch : OK",
    "- SKILL.md : present" if skill_exists else "- SKILL.md : missing",
    "- RTL/LTR parentheses : avoided",
    "الإجراء المقترح: ربط مصدر بيانات أو إشعار Telegram.",
]

report = "\n".join(lines)
print(report)
Path("report.txt").write_text(report, encoding="utf-8")
