#!/usr/bin/env python3
"""Clinic & Aesthetic Lead Qualifier Pro — scoring + digest + optional Telegram."""
import json
import os
import sys
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEADS_PATH = os.path.join(BASE_DIR, "sample_leads.json")
REPORT_DIR = os.path.join(os.path.dirname(BASE_DIR), "..", "reports")
REPORT_PATH = os.path.join(REPORT_DIR, "clinic_qualifier_latest.md")

# Budget thresholds in MAD
HIGH_BUDGET = 20000
MED_BUDGET = 5000
# Urgency: days until desired action
URGENT_DAYS = 3
SOON_DAYS = 10

def score_lead(lead):
    score = 0
    budget = lead.get("budget_mad", 0)
    urgency = lead.get("urgency_days", 999)
    channel = lead.get("channel", "")
    notes = (lead.get("notes") or "").lower()

    # Budget weight
    if budget >= HIGH_BUDGET:
        score += 40
    elif budget >= MED_BUDGET:
        score += 25
    else:
        score += 10

    # Urgency weight
    if urgency <= URGENT_DAYS:
        score += 30
    elif urgency <= SOON_DAYS:
        score += 18
    else:
        score += 5

    # Channel weight (high-intent channels)
    if channel in ("WhatsApp", "Referral"):
        score += 15
    elif channel in ("Instagram", "Website"):
        score += 10
    else:
        score += 5

    # Engagement signals from notes
    if any(k in notes for k in ("très intéress", "interested", "rdv", "consultation")):
        score += 10
    if any(k in notes for k in ("hésite", "pas de réponse", "en attente", "pas de budget")):
        score -= 5

    score = max(0, min(100, score))

    if score >= 70:
        classification = "HOT"
    elif score >= 45:
        classification = "WARM"
    else:
        classification = "COLD"

    # Follow-up risk: high urgency + no recent reply signals
    followup_risk = False
    if urgency <= SOON_DAYS and any(k in notes for k in ("pas de réponse", "en attente", "pas de retour")):
        followup_risk = True
    if "pas de budget" in notes:
        followup_risk = True

    return score, classification, followup_risk

def reply_draft(lead, classification):
    name = lead["name"].split()[0]
    service = lead["service"]
    city = lead["city"]
    if classification == "HOT":
        return (f"Bonjour {name}, merci pour votre intérêt pour {service}. "
                f"Nous avons des créneaux cette semaine à {city}. "
                f"Souhaitez-vous réserver une consultation gratuite ? Répondez ici et je vous confirme l'horaire.")
    if classification == "WARM":
        return (f"Bonjour {name}, merci pour votre message concernant {service}. "
                f"Je vous envoie les détails, tarifs et photos avant/après. "
                f"Quel jour vous conviendrait pour une consultation à {city} ?")
    return (f"Bonjour {name}, merci pour votre intérêt pour {service}. "
            f"Voici notre brochure et nos tarifs indicatifs. "
            f"N'hésitez pas à revenir vers nous quand vous serez prêt(e).")

def build_digest(leads):
    results = []
    for lead in leads:
        score, cls, risk = score_lead(lead)
        results.append({
            "lead": lead,
            "score": score,
            "classification": cls,
            "followup_risk": risk,
            "reply": reply_draft(lead, cls),
        })

    # Sort by score desc
    results.sort(key=lambda r: r["score"], reverse=True)

    hot = [r for r in results if r["classification"] == "HOT"]
    warm = [r for r in results if r["classification"] == "WARM"]
    cold = [r for r in results if r["classification"] == "COLD"]
    risk_list = [r for r in results if r["followup_risk"]]

    lines = []
    lines.append("# Clinic & Aesthetic Lead Qualifier Pro — Digest")
    lines.append("")
    lines.append(f"_Généré le {datetime.now().strftime('%Y-%m-%d %H:%M')}_")
    lines.append("")
    lines.append("## ملخص سريع للسكرتارية")
    lines.append("")
    hot_leads = [r for r in results if r["classification"] == "HOT"]
    overdue = [r for r in results if r["followup_risk"]]
    if hot_leads:
        lines.append("**اتصل أولاً:** " + "، ".join(f"{r['lead']['name']} ({r['lead']['service']})" for r in hot_leads))
    else:
        lines.append("**اتصل أولاً:** لا يوجد leads ساخنون.")
    lines.append(f"**متابعة متأخرة:** {len(overdue)} lead.")
    lines.append("**خطة عمل:** اتصل بـ HOT leads اليوم، ثم أرسل مسودات الردود لـ WARM، وأعد تفعيل COLD via WhatsApp.")
    lines.append("")
    lines.append("## Résumé exécutif (عربي)")
    lines.append("")
    lines.append(f"تم تحليل {len(leads)} leads: {len(hot)} ساخن (HOT)، {len(warm)} دافئ (WARM)، {len(cold)} بارد (COLD).")
    if risk_list:
        lines.append(f"⚠️ {len(risk_list)} leads بخطر فقدان المتابعة (follow-up risk).")
    else:
        lines.append("✅ لا يوجد خطر فقدان متابعة.")
    lines.append("")
    lines.append("### Top actions")
    for r in results[:3]:
        lines.append(f"- **{r['lead']['name']}** ({r['lead']['service']}) — {r['classification']} ({r['score']}/100) — {r['lead']['city']}")
    lines.append("")

    lines.append("## Classement détaillé")
    lines.append("")
    lines.append("| # | Lead | Service | Budget (MAD) | Urgence (j) | Ville | Canal | Score | Classe | Risque follow-up |")
    lines.append("|---|------|---------|-------------|-------------|-------|-------|-------|--------|------------------|")
    for i, r in enumerate(results, 1):
        l = r["lead"]
        risk = "⚠️" if r["followup_risk"] else "—"
        lines.append(f"| {i} | {l['name']} | {l['service']} | {l['budget_mad']} | {l['urgency_days']} | {l['city']} | {l['channel']} | {r['score']} | {r['classification']} | {risk} |")
    lines.append("")

    lines.append("## Brouillons de réponse prêts à envoyer")
    lines.append("")
    for r in results:
        l = r["lead"]
        lines.append(f"### {l['name']} — {l['service']} ({r['classification']})")
        lines.append("")
        lines.append(f"> {r['reply']}")
        lines.append("")

    lines.append("---")
    lines.append("_Clinic & Aesthetic Lead Qualifier Pro — demo module_")

    return "\n".join(lines) + "\n", results

def send_telegram(text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return False, "Telegram credentials not set; skipping."
    try:
        import urllib.request
        import urllib.parse
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}).encode()
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return True, f"Telegram sent (HTTP {resp.status})."
    except Exception as e:
        return False, f"Telegram error: {e}"

def main():
    with open(LEADS_PATH, "r", encoding="utf-8") as f:
        leads = json.load(f)

    digest, results = build_digest(leads)

    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(digest)
    print(f"Report written: {REPORT_PATH}")

    # Executive summary in Arabic for Telegram
    hot = [r for r in results if r["classification"] == "HOT"]
    warm = [r for r in results if r["classification"] == "WARM"]
    cold = [r for r in results if r["classification"] == "COLD"]
    risk = [r for r in results if r["followup_risk"]]
    summary = (f"📊 Clinic Qualifier — {len(leads)} leads\n"
               f"🔥 HOT: {len(hot)} | 🌡️ WARM: {len(warm)} | ❄️ COLD: {len(cold)}\n"
               f"⚠️ Follow-up risk: {len(risk)}\n"
               f"Top: " + ", ".join(f"{r['lead']['name']}({r['score']})" for r in results[:3]))
    ok, msg = send_telegram(summary)
    print(msg)

    # Print digest to stdout as well
    print("\n--- DIGEST PREVIEW ---")
    print(digest[:1500])

if __name__ == "__main__":
    # Allow overriding leads file via argv
    if len(sys.argv) > 1:
        LEADS_PATH = sys.argv[1]
    main()
