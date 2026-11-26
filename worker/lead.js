// tvunat-lead - צד השרת של טופס "השאירו פרטים" באתר תבונת הלב.
//
// האתר סטטי (GitHub Pages) ולכן אין לו צד שרת. הפונקציה הזאת היא כל צד
// השרת, רצה על Cloudflare Workers בחינם, ושולחת את הפנייה במייל לאנג'לה
// דרך Composio, מחשבון הג'ימייל שכבר מחובר ל-AIOS. אין שירות טפסים חיצוני
// שרואה את הלידים, וזה חשוב כאן במיוחד: מדובר בפניות של משפחות.
//
// הנמען אנג'לה בלבד. יעקב לא מקבל עותק, כי בטופס כתוב "הפרטים מגיעים אליי
// בלבד". (עותק נשאר בתיקיית "נשלחו" של החשבון השולח - זו מגבלת השליחה
// מג'ימייל של יעקב, ויורדת כשיהיה לה שולח משלה.)
//
// סודות ה-Worker (לא בקוד): COMPOSIO_API_KEY, TEST_TOKEN.
// בקשה עם הכותרת X-Test שערכה TEST_TOKEN נשלחת ליעקב ולא לאנג'לה - כך
// בודקים את הטופס מקצה לקצה בלי לשלוח לה פנייה מזויפת.

const ALLOWED = [
  "https://maor0072-ctrl.github.io",
  "https://tvunathalev.co.il",
  "https://www.tvunathalev.co.il",
  "https://angelaaslizada.co.il",
  "https://www.angelaaslizada.co.il",
  "http://127.0.0.1:8903",
];
const TO = "asli.angi@gmail.com";
const TEST_TO = "maor0072@gmail.com";
const FROM = "אתר תבונת הלב <maor0072@gmail.com>";
const COMPOSIO_USER = "maor0072@gmail.com";
const GMAIL_ACCOUNT = "ca_NGVDA1Vrsmz0";

function cors(origin) {
  const allow = ALLOWED.includes(origin) ? origin : ALLOWED[0];
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-Test",
    "Access-Control-Max-Age": "86400",
  };
}

const esc = (s) =>
  String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function row(label, value, ltr) {
  if (!value) return "";
  const v = ltr ? `<span dir="ltr">${esc(value)}</span>` : esc(value);
  return `<tr><td dir="rtl" style="padding:6px 0 6px 14px;color:#4a453e;white-space:nowrap">${label}</td>` +
         `<td dir="rtl" style="padding:6px 0;color:#1c1a17"><strong>${v}</strong></td></tr>`;
}

const b64 = (str) => {
  const bytes = new TextEncoder().encode(str);
  let bin = "";
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin);
};

// MIME בנוי ביד: הכלי המובנה של ג'ימייל לא מצהיר על קידוד, והעברית יוצאת ג'יבריש.
function encodeHeader(v) {
  const m = /^(.*?)\s*<([^>]+)>$/.exec(v);
  if (!m) return v;
  return `=?UTF-8?B?${b64(m[1])}?= <${m[2]}>`;
}

function mime({ to, subject, html }) {
  const lines = [
    `To: ${to}`,
    `From: ${encodeHeader(FROM)}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`,
    "MIME-Version: 1.0",
    'Content-Type: text/html; charset="UTF-8"',
    "Content-Transfer-Encoding: base64",
    "",
    b64(html),
  ];
  return b64(lines.join("\r\n")).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

async function sendMail(env, raw) {
  const res = await fetch("https://backend.composio.dev/api/v3/tools/execute/proxy", {
    method: "POST",
    headers: { "x-api-key": env.COMPOSIO_API_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({
      user_id: COMPOSIO_USER,
      connected_account_id: GMAIL_ACCOUNT,
      endpoint: "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
      method: "POST",
      body: { raw },
    }),
  });
  // ה-proxy עוטף את תשובת ג'ימייל; 200 שלו אינו הצלחה - בודקים את status שבפנים.
  if (!res.ok) { console.log("proxy failed", res.status); return false; }
  const out = await res.json().catch(() => null);
  const ok = out && out.status >= 200 && out.status < 300;
  if (!ok) console.log("gmail rejected", JSON.stringify(out).slice(0, 400));
  return ok;
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const headers = cors(origin);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers });
    if (request.method !== "POST") return new Response("method not allowed", { status: 405, headers });

    let d;
    try { d = await request.json(); } catch { return new Response("bad json", { status: 400, headers }); }

    // מלכודת ספאם: שדה שאדם לא רואה. 200 בכוונה - בוט שמקבל שגיאה מנסה שוב.
    if (d.website) return new Response("ok", { status: 200, headers });

    const name = String(d.name || "").trim().slice(0, 120);
    const phone = String(d.phone || "").trim().slice(0, 40);
    const message = String(d.message || "").trim().slice(0, 2000);
    if (!name) return new Response("missing name", { status: 400, headers });
    const digits = phone.replace(/[\s\-().]/g, "");
    if (!/^(\+?972|0)\d{8,9}$/.test(digits) && !/^\+\d{9,15}$/.test(digits))
      return new Response("bad phone", { status: 400, headers });

    const isTest = env.TEST_TOKEN && request.headers.get("X-Test") === env.TEST_TOKEN;
    const page = String(d.page || "").slice(0, 80);

    const html =
      `<div dir="rtl" style="font-family:Arial,sans-serif;font-size:16px;line-height:1.7;color:#1c1a17">` +
      `<h2 dir="rtl" style="margin:0 0 14px">פנייה חדשה מהאתר</h2>` +
      `<table dir="rtl" style="border-collapse:collapse">` +
      row("שם", name) +
      row("טלפון", phone, true) +
      `</table>` +
      (message
        ? `<p dir="rtl" style="margin:18px 0 6px;color:#4a453e">מה כתב/ה:</p>` +
          `<div dir="rtl" style="background:#f4efe8;border-right:4px solid #8a6f5a;padding:14px 18px;` +
          `border-radius:8px;white-space:pre-wrap">${esc(message)}</div>`
        : `<p dir="rtl" style="margin:18px 0 0;color:#4a453e">לא נכתבה הודעה.</p>`) +
      `<p dir="rtl" style="margin-top:22px;font-size:13px;color:#8a8478">` +
      `נשלח מטופס "השאירו פרטים" באתר תבונת הלב` +
      (page ? ` (עמוד <span dir="ltr">${esc(page)}</span>)` : "") +
      `. כדי לחזור לפונה - להתקשר או לכתוב בוואטסאפ למספר שלמעלה.</p></div>`;

    const ok = await sendMail(env, mime({
      to: isTest ? TEST_TO : TO,
      subject: (isTest ? "[בדיקה] " : "") + `פנייה מהאתר: ${name}`,
      html,
    }));
    if (!ok) return new Response("send failed", { status: 502, headers });
    return new Response("ok", { status: 200, headers });
  },
};
