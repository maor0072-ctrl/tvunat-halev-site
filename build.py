#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build the static site for אנג'לה אסליזדה - ייעוץ משפחתי וזוגי.

Static HTML, no framework. `pages/*.html` holds body fragments; the shared
header, nav and footer live in `_shell-head.html` / `_shell-foot.html`.

    py build/binat-halev-site/build.py

*The business name is open.* It lives in ONE place - `SITE["name"]` below -
and every page reaches it through `{{NAME}}`. When she decides, change that
line, rebuild, and every page, title and footer follows. Never type the name
into a page by hand.

Every other value she still owes (phone, WhatsApp, email, lead endpoint,
domain) sits in the same dict. An empty value is not an error: the template
hides whatever depends on it, so the skeleton builds and renders today.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

SITE = {
    # שם העסק - פתוח. משתנה אחד, וכל האתר נגזר ממנו.
    "name": "תבונת הלב",
    "owner": "אנג'לה אסליזדה",
    "title": "ייעוץ אישי, זוגי ומשפחתי · הנחיית הורים · סדנאות והרצאות",  # שורת העיסוק מהכרטיס, בקשתה 25.10
    "address": "מנדלסון 11, פתח תקווה",
    # ימי הקליניקה, לשונה (18.10.2026). אין שעות מענה - לכן אין כפתור "התקשרו".
    "days": "בעיקר ביום ב' אחר הצהריים ובערב, וביום ד' מהבוקר ועד הערב. ביום ה' לעיתים רחוקות, וביום ו' אין מפגשים.",
    # מאנג'לה, 26.11.2026 ("נייד 0526-50-53-82"). ריק = מוסתר באתר.
    "whatsapp": "972526505382",   # ספרות בלבד, בפורמט בינלאומי
    "email": "asli.angi@gmail.com",  # נמען הטופס (ב-worker/lead.js); לא מוצג באתר
    "domain": "",  # tvunathalev.co.il (נרכש 25.10.2026) - נכתב רק כששרתי השם מחוברים; CNAME מוקדם מפנה את תצוגת github.io לכתובת שעוד לא עובדת
    # הטופס שולח ל-worker/lead.js (Cloudflare, tvunat-lead), שמעביר במייל לאנג'לה.
    # פריסה: py scripts/deploy_tvunat_worker.py. יושב על route בדומיין של רשימו
    # כי workers.dev נחסם אצל חלק מהגולשים - לעבור ל-api.tvunathalev.co.il
    # כשהדומיין יהיה בקלאודפלייר. ריק = הטופס פותח וואטסאפ עם הפרטים.
    "lead_endpoint": "https://api.reshimu.co.il/tvunat",
    # משובי תלמידות: אין. ב-26.11.2026 (21:30) אנג'לה כתבה שאין אישור מאף תלמידה,
    # וירדו גם מהקוד (הריפו ציבורי). משובים חדשים יגיעו מתלמידות שסיימו, רק עם
    # אישור בכתב - לעטוף ב-<!--IF testimonials--> ... <!--END--> ולהדליק כאן.
    "testimonials": False,
}

# קובץ -> (מפתח ניווט, כותרת, תיאור). רק חמשת עמודי השלב הראשון (אפיון, פרק 3).
PAGES = {
    "index.html": ("home", "{{NAME}} | ייעוץ משפחתי וזוגי - {{OWNER}}",
                   "ייעוץ משפחתי וזוגי לשני הורים שרוצים לחזור לדבר. פתח תקווה."),
    "horut.html": ("horut", "כשאתם לא מסכימים על החינוך | {{NAME}} - {{OWNER}}",
                   "אחד אומר לא, השני אומר כן, והילד למד מזמן למי לפנות. ייעוץ לשני ההורים, גם כשרק אחד מוכן לבוא."),
    "odot.html": ("odot", "אודות {{OWNER}} | {{NAME}}",
                  "שלושים שנה במערכת החינוך, הכשרה תלת-שנתית במכון שינוי, והסמכה כמנחת הורים מטעם משרד החינוך."),
    "kesher.html": ("kesher", "השאירו פרטים | {{NAME}} - {{OWNER}}",
                    "השאירו שם וטלפון ואחזור אליכם לשיחת היכרות קצרה, ללא עלות. מנדלסון 11, פתח תקווה."),
    "zugiut.html": ("zugiut", "זוגיות | {{NAME}} - {{OWNER}}",
                    "ייעוץ זוגי לשניים שרוצים להישאר ביחד: כשכל שיחה נגמרת בוויכוח, או כשכבר רק מנהלים בית."),
    "shalom-im-atzmi.html": ("shalom", "שלום עם עצמי | {{NAME}} - {{OWNER}}",
                    "מפגש אישי, בלי שאף אחד יישפט. לפעמים העבודה על הבית מתחילה מהאדם עצמו."),
    "hora.html": ("hora", "הוראה והנחיית קבוצות | {{NAME}} - {{OWNER}}",
                    "הכשרה והדרכה למנחות הורים ולמנחות קבוצות."),
    "irgunim.html": ("irgunim", "סדנאות והרצאות לארגונים | {{NAME}} - {{OWNER}}",
                     "סדנאות והרצאות להורים עובדים: נושא אחד, מועד אחד, עד 25 משתתפים."),
}

# עמודי השלב השני. קישור אליהם מפנה בינתיים לטופס, ולכן אין באתר קישור שבור.
LATER = {"achim.html"}


def esc(s) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def fill(text: str) -> str:
    text = (text.replace("{{NAME}}", esc(SITE["name"]))
                .replace("{{OWNER}}", esc(SITE["owner"]))
                .replace("{{TITLE_LINE}}", esc(SITE["title"]))
                .replace("{{ADDRESS}}", esc(SITE["address"]))
                .replace("{{DAYS}}", esc(SITE["days"]))
                .replace("{{LEAD_ENDPOINT}}", esc(SITE["lead_endpoint"]))
                .replace("{{WHATSAPP}}", esc(SITE["whatsapp"])))
    for later in LATER:
        text = text.replace(f'href="{later}"', 'href="kesher.html#form"')
    # מקטעים שתלויים בערך שעדיין חסר: <!--IF whatsapp--> ... <!--END-->
    for key in ("whatsapp", "email", "testimonials"):
        start, end = f"<!--IF {key}-->", "<!--END-->"
        while start in text:
            a = text.index(start)
            b = text.index(end, a) + len(end)
            inner = text[a + len(start):b - len(end)]
            text = text[:a] + (inner if SITE[key] else "") + text[b:]
    return text.replace("{{EMAIL}}", esc(SITE["email"]))


def main():
    head = (HERE / "_shell-head.html").read_text(encoding="utf-8")
    foot = (HERE / "_shell-foot.html").read_text(encoding="utf-8")
    for name, (active, title, desc) in PAGES.items():
        h = head.replace("{{PAGE_TITLE}}", title).replace("{{DESC}}", desc)
        for key in ("home", "horut", "zugiut", "shalom", "hora", "odot", "kesher", "irgunim"):
            h = h.replace("{{NAV_%s}}" % key.upper(),
                          ' aria-current="page"' if key == active else "")
        body = (HERE / "pages" / name).read_text(encoding="utf-8")
        out = fill(h + "\n" + body.rstrip() + "\n" + foot)
        (HERE / name).write_text(out, encoding="utf-8")
        print("  " + name)
    cname = HERE / "CNAME"
    if SITE["domain"]:
        cname.write_text(SITE["domain"] + "\n", encoding="utf-8")
    elif cname.exists():
        cname.unlink()
    print(f"נבנו {len(PAGES)} עמודים. שם העסק: {SITE['name']}")


if __name__ == "__main__":
    main()
