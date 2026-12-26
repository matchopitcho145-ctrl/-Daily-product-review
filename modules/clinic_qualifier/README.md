# Clinic & Aesthetic Lead Qualifier Pro

## عرض للعميل
نظام تأهيل العملاء المحتملين (Leads) للعيادات التجميلية: يقرأ leads، يمنح كل lead نقاط (0-100)، ويصنّفها إلى HOT/WARM/COLD، ويحدد مخاطر فقدان المتابعة، ويولد ملخصاً تنفيذياً بالعربية ومسودات ردود جاهزة للإرسال.

## البنية (Architecture)
- `sample_leads.json` — بيانات تجريبية (8 leads)
- `qualify_leads.py` — التقييم + التصنيف + التقرير + إرسال Telegram (اختياري)
- الإخراج: `reports/clinic_qualifier_latest.md`

## التسعير / Demo
- Demo: تشغيل محلي (python qualify_leads.py)
- Basic: 499 MAD/شهر — حتى 200 lead/شهر
- Pro: 1499 MAD/شهر — leads غير محدودة + Telegram + تخصيص

## استخدام Demo
1. `cd modules/clinic_qualifier`
2. `python qualify_leads.py`
3. افتح `reports/clinic_qualifier_latest.md`

## متغيرات البيئة (اختياري)
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`
