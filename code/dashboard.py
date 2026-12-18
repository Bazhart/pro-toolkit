"""Step 5: one self-contained HTML dashboard (no internet needed, no images, opens in any browser).

    python dashboard.py --team       # output/dashboard-team.html     (money columns removed: safe to share)
    python dashboard.py --private    # output/dashboard-private.html  (everything: keep it for yourself)
    python dashboard.py              # both

Tabs: Overview (KPIs), Accounts, Users (filterable), Outreach, Feedback.
Charts are drawn in SVG inside the page. Light and dark mode follow your computer
(and a button switches them). Font: Manrope if installed, else the system font.

The team build removes every column listed in [team_build] sensitive_columns.
ALWAYS run check_team_build.py before sharing it (run_weekly.py does it for you).
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

from common import connect, get_logger, load_config, path_of


def _table(con, name: str) -> list[dict]:
    try:
        rows = [dict(r) for r in con.execute(f"SELECT * FROM {name}")]
    except Exception:  # table not built yet (e.g. feedback step skipped)
        return []
    return [r for r in rows if "empty" not in r]


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "_", name.lower()).strip("_")


def strip_sensitive(rows: list[dict], sensitive: list[str]) -> list[dict]:
    """Remove every column whose name matches a sensitive column (case and spaces ignored)."""
    banned = {_norm(s) for s in sensitive}
    return [{k: v for k, v in row.items() if _norm(k) not in banned} for row in rows]


def collect(cfg: dict, team: bool) -> dict:
    con = connect(cfg)
    try:
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
        weekly = [dict(r) for r in con.execute(
            "SELECT week, SUM(actions) AS actions, SUM(active) AS active_users, COUNT(*) AS users_with_actions "
            "FROM weekly_user_stats GROUP BY week ORDER BY week")]
        data = {
            "team": team,
            "company": cfg["company"]["name"],
            "core_action": cfg["company"]["core_action"],
            "threshold": cfg["metrics"]["active_week_threshold"],
            "as_of": meta.get("as_of"),
            "latest_week": meta.get("latest_closed_week"),
            "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "weekly": weekly[-16:],
            "accounts": _table(con, "health_accounts"),
            "users": _table(con, "health_users"),
            "outreach": _table(con, "outreach"),
            "rates": _table(con, "feedback_rates"),
            "triage": _table(con, "feedback_triage"),
            "feedback_per": cfg["feedback"]["per_actions"],
        }
    finally:
        con.close()
    if team:
        sensitive = cfg["team_build"]["sensitive_columns"]
        for key in ("accounts", "users", "outreach", "rates", "triage"):
            data[key] = strip_sensitive(data[key], sensitive)
    return data


def render(data: dict) -> str:
    # "</" is escaped so a comment containing "</script>" can never break the page.
    blob = json.dumps(data, ensure_ascii=False, default=str).replace("</", "<\\/")
    title = f"{data['company']} - customer health ({'team' if data['team'] else 'private'})"
    return PAGE.replace("__TITLE__", title).replace("__DATA__", blob)


def build(cfg: dict, team: bool, log=None) -> Path:
    log = log or get_logger()
    path = path_of(cfg, "output_dir") / ("dashboard-team.html" if team else "dashboard-private.html")
    path.write_text(render(collect(cfg, team)), encoding="utf-8")
    log.info("Dashboard (%s): %s", "team" if team else "private", path)
    return path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the HTML dashboard(s).")
    parser.add_argument("--config")
    parser.add_argument("--team", action="store_true", help="only the team build (sensitive columns removed)")
    parser.add_argument("--private", action="store_true", help="only the private build")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    both = not args.team and not args.private
    if args.team or both:
        build(cfg, team=True)
    if args.private or both:
        build(cfg, team=False)
    return 0


# --------------------------------------------------------------------------- the page
# Plain HTML + CSS + JavaScript. The data is inserted where __DATA__ is.

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{
  --bg:#f5f6f8;--card:#ffffff;--ink:#16181d;--muted:#5d6472;--line:#e3e6eb;--accent:#3a5bd9;
  --good:#1f8a5b;--good-bg:#e3f4ec;--warn:#a86a00;--warn-bg:#fdf1dc;--bad:#c0392b;--bad-bg:#fbe5e2;
  --neutral-bg:#eef0f3;--shadow:0 1px 2px rgba(16,24,40,.06),0 1px 3px rgba(16,24,40,.08);
}
@media (prefers-color-scheme:dark){:root:not(.light){
  --bg:#0f1115;--card:#181b21;--ink:#e9ecf1;--muted:#9aa3b2;--line:#2a2f38;--accent:#7f9cff;
  --good:#4cc38a;--good-bg:#173226;--warn:#f0b54a;--warn-bg:#3a2d14;--bad:#ff7b6b;--bad-bg:#3d1d1a;
  --neutral-bg:#232731;--shadow:none;}}
:root.dark{
  --bg:#0f1115;--card:#181b21;--ink:#e9ecf1;--muted:#9aa3b2;--line:#2a2f38;--accent:#7f9cff;
  --good:#4cc38a;--good-bg:#173226;--warn:#f0b54a;--warn-bg:#3a2d14;--bad:#ff7b6b;--bad-bg:#3d1d1a;
  --neutral-bg:#232731;--shadow:none;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:Manrope,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-size:14px;line-height:1.45}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;padding:20px 28px 8px}
h1{font-size:20px;margin:0;font-weight:700}
.sub{color:var(--muted);font-size:13px}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:600;background:var(--neutral-bg);color:var(--muted);margin-left:8px}
.badge.private{background:var(--bad-bg);color:var(--bad)}
nav{display:flex;gap:6px;padding:8px 28px;flex-wrap:wrap}
nav button,.ghost{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:7px 14px;border-radius:999px;cursor:pointer;font:inherit}
nav button.on{background:var(--ink);color:var(--card);border-color:var(--ink)}
main{padding:12px 28px 40px}
section{display:none}section.on{display:block}
.bento{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px;margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;box-shadow:var(--shadow)}
.card.wide{grid-column:span 2}.card.full{grid-column:1/-1}
.kpi{font-size:28px;font-weight:700;letter-spacing:-.02em}
.label{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em;font-weight:600}
.hint{color:var(--muted);font-size:12px;margin-top:4px}
.pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}
.good{background:var(--good-bg);color:var(--good)}.warn{background:var(--warn-bg);color:var(--warn)}
.bad{background:var(--bad-bg);color:var(--bad)}.neutral{background:var(--neutral-bg);color:var(--muted)}
.tablewrap{overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}
table{border-collapse:collapse;width:100%;min-width:860px}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;color:var(--muted);font-weight:600;cursor:pointer;position:sticky;top:0;background:var(--card);white-space:nowrap}
tr:last-child td{border-bottom:none}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
input,select{font:inherit;padding:7px 10px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}
.bar{display:flex;height:14px;border-radius:999px;overflow:hidden;background:var(--neutral-bg);margin:10px 0}
.legend{display:flex;flex-wrap:wrap;gap:10px;font-size:12px;color:var(--muted)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:middle}
svg text{fill:var(--muted);font-size:10px}
h2{font-size:15px;margin:18px 0 10px}
.empty{color:var(--muted);padding:18px}
</style>
</head>
<body>
<header>
  <div><h1 id="title"></h1><div class="sub" id="subtitle"></div></div>
  <button class="ghost" id="theme" title="Switch light / dark">Light / dark</button>
</header>
<nav id="tabs"></nav>
<main>
  <section id="overview"></section>
  <section id="accounts"></section>
  <section id="users"></section>
  <section id="outreach"></section>
  <section id="feedback"></section>
</main>
<script>
const D = __DATA__;
const TABS = [["overview","Overview"],["accounts","Accounts"],["users","Users"],["outreach","Outreach"],["feedback","Feedback"]];
const HEALTHY = ["Champion","Growing","Core Regular"];
const LEVEL = {"Champion":0,"Growing":0,"Core Regular":0,"New / Onboarding":1,"Light User":2,"Short Gap":2,
  "Declining":3,"Never Activated":4,"Trial Only":4,"At Risk":4,"Dormant":5};
const CAT_COLOR = {"Champion":"#1f8a5b","Growing":"#38a169","Core Regular":"#68b88e","New / Onboarding":"#3a5bd9",
  "Light User":"#9aa3b2","Short Gap":"#c9b26b","Declining":"#e09a2d","Never Activated":"#b07cc6",
  "Trial Only":"#d77fa1","At Risk":"#e0583e","Dormant":"#8e2b20"};

const esc = v => String(v === null || v === undefined ? "" : v)
  .replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num = v => (v === "" || v === null || v === undefined || isNaN(+v)) ? null : +v;
const catPill = c => { const l = LEVEL[c]; const k = l === undefined ? "neutral" : l <= 0 ? "good" : l <= 2 ? "neutral" : l === 3 ? "warn" : "bad";
  return `<span class="pill ${k}">${esc(c)}</span>`; };
const statusPill = s => `<span class="pill ${s==="healthy"?"good":s==="critical"?"bad":"warn"}">${esc(s)}</span>`;
const changePill = c => c==="Riskier" ? `<span class="pill bad">Riskier</span>` : c==="Improved" ? `<span class="pill good">Improved</span>`
  : c==="New" ? `<span class="pill neutral">New</span>` : `<span class="sub">same</span>`;

function spark(values, w = 110, h = 28) {
  const v = values.map(Number); if (!v.length) return "";
  const max = Math.max(1, ...v), step = v.length > 1 ? w / (v.length - 1) : 0;
  const pts = v.map((y, i) => `${(i * step).toFixed(1)},${(h - 2 - (y / max) * (h - 4)).toFixed(1)}`).join(" ");
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><polyline fill="none" stroke="var(--accent)" stroke-width="1.6" points="${pts}"/></svg>`;
}

function lineChart(rows, key, label) {
  const W = 640, H = 180, P = 28, v = rows.map(r => +r[key] || 0);
  if (!v.length) return `<div class="empty">No closed weeks yet.</div>`;
  const max = Math.max(1, ...v), step = v.length > 1 ? (W - 2 * P) / (v.length - 1) : 0;
  const xy = v.map((y, i) => [P + i * step, H - P - (y / max) * (H - 2 * P)]);
  const pts = xy.map(p => p.map(n => n.toFixed(1)).join(",")).join(" ");
  const area = `${P},${H - P} ${pts} ${(P + (v.length - 1) * step).toFixed(1)},${H - P}`;
  const ticks = rows.map((r, i) => i % 3 === 0 || i === rows.length - 1
    ? `<text x="${xy[i][0]}" y="${H - 8}" text-anchor="middle">${esc(r.week.slice(5))}</text>` : "").join("");
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${esc(label)}">
    <line x1="${P}" y1="${H-P}" x2="${W-P}" y2="${H-P}" stroke="var(--line)"/>
    <text x="${P}" y="14">${esc(label)} (max ${max})</text>
    <polygon points="${area}" fill="var(--accent)" opacity=".12"/>
    <polyline points="${pts}" fill="none" stroke="var(--accent)" stroke-width="2"/>${ticks}</svg>`;
}

function table(rows, cols, opts = {}) {
  if (!rows.length) return `<div class="tablewrap"><div class="empty">${esc(opts.empty || "Nothing here.")}</div></div>`;
  const id = "t" + Math.random().toString(36).slice(2, 8);
  const head = cols.map((c, i) => `<th data-i="${i}">${esc(c[1])}</th>`).join("");
  const body = rows.map(r => "<tr>" + cols.map(c => `<td>${c[2] ? c[2](r[c[0]], r) : esc(r[c[0]])}</td>`).join("") + "</tr>").join("");
  setTimeout(() => sortable(id, rows, cols), 0);
  return `<div class="tablewrap"><table id="${id}"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function sortable(id, rows, cols) {
  const t = document.getElementById(id); if (!t) return; let dir = 1, last = -1;
  t.querySelectorAll("th").forEach(th => th.onclick = () => {
    const i = +th.dataset.i, k = cols[i][0]; dir = last === i ? -dir : 1; last = i;
    const sorted = [...rows].sort((a, b) => { const x = num(a[k]), y = num(b[k]);
      return (x !== null && y !== null ? x - y : String(a[k]).localeCompare(String(b[k]))) * dir; });
    t.querySelector("tbody").innerHTML = sorted.map(r => "<tr>" + cols.map(c => `<td>${c[2] ? c[2](r[c[0]], r) : esc(r[c[0]])}</td>`).join("") + "</tr>").join("");
  });
}

function overview() {
  const u = D.users, a = D.accounts, n = u.length || 1;
  const healthy = u.filter(x => HEALTHY.includes(x.category)).length;
  const risky = u.filter(x => (LEVEL[x.category] || 0) >= 4).length;
  const riskier = u.filter(x => x.change === "Riskier").length;
  const st = s => a.filter(x => x.status === s).length;
  const recent = D.rates.filter(r => r.week >= (D.weekly.length > 4 ? D.weekly[D.weekly.length - 4].week : ""));
  const nr = recent.reduce((s, r) => s + (+r.ratings || 0), 0);
  const avg = nr ? (recent.reduce((s, r) => s + (+r.avg_rating || 0) * (+r.ratings || 0), 0) / nr).toFixed(2) : "-";
  const low = recent.reduce((s, r) => s + (+r.stars_le2 || 0), 0);
  const counts = {}; u.forEach(x => counts[x.category] = (counts[x.category] || 0) + 1);
  const order = Object.keys(CAT_COLOR).filter(c => counts[c]);
  const bar = order.map(c => `<div title="${esc(c)}: ${counts[c]}" style="width:${100 * counts[c] / n}%;background:${CAT_COLOR[c]}"></div>`).join("");
  const legend = order.map(c => `<span><span class="dot" style="background:${CAT_COLOR[c]}"></span>${esc(c)} ${counts[c]}</span>`).join("");
  const last = D.weekly[D.weekly.length - 1] || {};
  document.getElementById("overview").innerHTML = `<div class="bento">
    <div class="card"><div class="label">Accounts</div><div class="kpi">${a.length}</div>
      <div class="hint"><span class="pill good">${st("healthy")} healthy</span> <span class="pill warn">${st("watch")} watch</span> <span class="pill bad">${st("critical")} critical</span></div></div>
    <div class="card"><div class="label">Users scored</div><div class="kpi">${u.length}</div><div class="hint">${Math.round(100 * healthy / n)}% healthy</div></div>
    <div class="card"><div class="label">At risk or worse</div><div class="kpi">${risky}</div><div class="hint">${riskier} got riskier this week</div></div>
    <div class="card"><div class="label">Active users last week</div><div class="kpi">${last.active_users || 0}</div><div class="hint">${D.threshold}+ ${esc(D.core_action)} in the week</div></div>
    <div class="card"><div class="label">Outreach this week</div><div class="kpi">${D.outreach.length}</div><div class="hint">drafts ready, nothing sent</div></div>
    <div class="card"><div class="label">Avg rating (4 wks)</div><div class="kpi">${avg}</div><div class="hint">${low} rating(s) of 2 stars or less</div></div>
    <div class="card full"><div class="label">Users by category</div><div class="bar">${bar}</div><div class="legend">${legend}</div></div>
    <div class="card wide"><div class="label">${esc(D.core_action)} per closed week</div>${lineChart(D.weekly, "actions", "All accounts")}</div>
    <div class="card wide"><div class="label">Active users per closed week</div>${lineChart(D.weekly, "active_users", "Active users")}</div>
  </div>
  <h2>Moved this week</h2>
  ${table(u.filter(x => x.change === "Riskier" || x.change === "Improved"), [["name","User"],["account_name","Account"],["last_week_category","Last week",catPill],["category","Now",catPill],["change","Change",changePill],["reason","Why"]], {empty: "Nobody changed category this week."})}`;
}

function accounts() {
  const skip = new Set(["weekly_actions","account_id"]);
  const cols = D.accounts.length ? Object.keys(D.accounts[0]).filter(k => !skip.has(k)) : [];
  const fmt = {status: statusPill, change: changePill, trend_pct: v => v === "" ? "-" : `${v > 0 ? "+" : ""}${esc(v)}%`, health_pct: v => `${esc(v)}%`};
  const cards = D.accounts.map(x => `<div class="card"><div style="display:flex;justify-content:space-between;gap:8px"><b>${esc(x.account)}</b>${statusPill(x.status)}</div>
    <div class="hint">${esc(x.users)} users, ${esc(x.healthy_users)} healthy, ${esc(x.at_risk_users)} at risk</div>
    ${spark(String(x.weekly_actions || "").split(";").filter(s => s !== ""))}
    <div class="hint">Trend ${x.trend_pct === "" ? "-" : (x.trend_pct > 0 ? "+" : "") + esc(x.trend_pct) + "%"} &middot; ${changePill(x.change)}</div></div>`).join("");
  document.getElementById("accounts").innerHTML = `<div class="bento">${cards}</div><h2>All columns</h2>` +
    table(D.accounts, cols.map(k => [k, k.replace(/_/g, " "), fmt[k]]), {empty: "No accounts."});
}

function users() {
  const cats = [...new Set(D.users.map(u => u.category))].sort((x, y) => LEVEL[y] - LEVEL[x]);
  const accs = [...new Set(D.users.map(u => u.account_name))].sort();
  const el = document.getElementById("users");
  el.innerHTML = `<div class="filters">
    <input id="fq" placeholder="Search name, email, reason..." size="28">
    <select id="fc"><option value="">All categories</option>${cats.map(c => `<option>${esc(c)}</option>`).join("")}</select>
    <select id="fa"><option value="">All accounts</option>${accs.map(c => `<option>${esc(c)}</option>`).join("")}</select>
    <select id="fx"><option value="">Any change</option><option>Riskier</option><option>Improved</option><option>New</option><option>Same</option></select>
    <span class="sub" id="fn"></span></div><div id="ut"></div>`;
  const cols = [["name","User"],["account_name","Account"],["category","Category",catPill],["reason","Why"],["quiet_weeks","Quiet wks"],
    ["recent_avg","Avg/wk (recent)"],["change","Change",changePill],["weeks","Last weeks",v => spark(String(v || "").split(";"))],["next_step","Next step"]];
  const draw = () => {
    const q = document.getElementById("fq").value.toLowerCase(), c = document.getElementById("fc").value,
      a = document.getElementById("fa").value, x = document.getElementById("fx").value;
    const rows = D.users.filter(u => (!c || u.category === c) && (!a || u.account_name === a) && (!x || u.change === x)
      && (!q || [u.name, u.email, u.reason, u.account_name].join(" ").toLowerCase().includes(q)));
    document.getElementById("fn").textContent = `${rows.length} of ${D.users.length}`;
    document.getElementById("ut").innerHTML = table(rows, cols, {empty: "No user matches these filters."});
  };
  el.querySelectorAll("input,select").forEach(i => i.oninput = draw); draw();
}

function outreach() {
  document.getElementById("outreach").innerHTML = `<p class="sub">Picked from usage only: people with several quiet closed weeks in a row, a few per account at most, nobody contacted recently. Drafts are in output/drafts. Nothing is sent from here.</p>` +
    table(D.outreach, [["name","User"],["account","Account"],["category","Category",catPill],["quiet_weeks","Quiet wks"],["reason","Why"],["variant","Template"],["subject","Subject"]], {empty: "Nobody to contact this week."});
}

function feedback() {
  const per = D.feedback_per, weeks = [...new Set(D.rates.map(r => r.week))].sort().slice(-8);
  const rows = D.rates.filter(r => weeks.includes(r.week));
  document.getElementById("feedback").innerHTML = `<h2>Low ratings per account and week (per ${per} ${esc(D.core_action)})</h2>` +
    table(rows, [["week","Week"],["account","Account"],["actions","Usage"],["ratings","Ratings"],["avg_rating","Avg"],
      ["stars_1","1 star"],["stars_le2","2 or less"],["stars_le3","3 or less"],[`stars_le2_per_${per}`,`2 or less per ${per}`]], {empty: "No ratings in the last weeks."}) +
    `<h2>Triage (edit the status in state/feedback_triage.csv)</h2>` +
    table(D.triage, [["date","Date"],["account","Account"],["rating","Stars"],["comment","Comment"],["status","Status",v => `<span class="pill ${v==="new"?"warn":"neutral"}">${esc(v)}</span>`],["owner","Owner"]], {empty: "No low rating to look at."});
}

document.getElementById("title").innerHTML = `${esc(D.company)} customer health <span class="badge ${D.team ? "" : "private"}">${D.team ? "Team build" : "Private build"}</span>`;
document.getElementById("subtitle").textContent = `Closed weeks up to the week of ${D.latest_week} (data as of ${D.as_of}). Generated ${D.generated}.`;
document.getElementById("tabs").innerHTML = TABS.map(([k, l]) => `<button data-k="${k}">${l}</button>`).join("");
const show = k => { document.querySelectorAll("nav button").forEach(b => b.classList.toggle("on", b.dataset.k === k));
  document.querySelectorAll("main section").forEach(s => s.classList.toggle("on", s.id === k)); location.hash = k; };
document.querySelectorAll("nav button").forEach(b => b.onclick = () => show(b.dataset.k));
document.getElementById("theme").onclick = () => { const r = document.documentElement;
  const dark = r.classList.contains("dark") || (!r.classList.contains("light") && matchMedia("(prefers-color-scheme: dark)").matches);
  r.classList.toggle("dark", !dark); r.classList.toggle("light", dark); };
overview(); accounts(); users(); outreach(); feedback();
show(TABS.some(t => t[0] === location.hash.slice(1)) ? location.hash.slice(1) : "overview");
</script>
</body>
</html>
"""


if __name__ == "__main__":
    raise SystemExit(main())
