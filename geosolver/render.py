"""
Turn a verification Report into the "card" - the figure plus the verified steps.
This runs downstream of the verifier: a step is only shown with a check if the
verifier confirmed it.
"""

import html

from geosolver.core import Report

_CSS = """
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;background:#f8fafc;color:#0f172a;line-height:1.55}
.wrap{max-width:980px;margin:0 auto;padding:28px 20px 60px}
.h1{font-size:22px;font-weight:700;margin:0 0 4px}.sub{color:#64748b;font-size:14px;margin:0 0 22px}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.04)}
.badge{display:inline-block;background:#eff6ff;color:#1d4ed8;border:1px solid #bfdbfe;border-radius:999px;padding:3px 11px;font-size:12px;font-weight:600;margin-bottom:12px}
.prob{font-size:15px}.prob .ru{color:#0f172a}.prob .en{color:#475569;font-style:italic;margin-top:6px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:20px}@media(max-width:720px){.grid{grid-template-columns:1fr}}
.figbox{display:flex;align-items:center;justify-content:center}.figbox svg{width:100%;max-width:560px;height:auto}
.ans{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:12px;padding:14px 16px;margin-bottom:18px}
.ans .lab{font-size:12px;color:#15803d;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
.ans .val{font-size:20px;font-weight:700;margin:6px 0 2px}.ans .chk{font-size:12.5px;color:#166534}
ol.steps{list-style:none;margin:0;padding:0}ol.steps li{display:flex;gap:12px;padding:12px 0;border-top:1px solid #eef2f7}ol.steps li:first-child{border-top:none}
.sn{flex:0 0 26px;height:26px;border-radius:50%;background:#1e293b;color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center}
.st{font-weight:650;font-size:14.5px}.sb{font-size:14px;color:#334155;margin:3px 0}.sv{font-size:12.5px;color:#059669}.sv.bad{color:#dc2626}
.foot{color:#64748b;font-size:12.5px;margin-top:22px;border-top:1px solid #e2e8f0;padding-top:14px}
"""


def card_html(report: Report, *, statement_ru: str, statement_en: str,
              answer_display: str, figure_svg: str = "",
              mode_note: str = "") -> str:
    e = html.escape
    steps = []
    for i, s in enumerate(report.steps, 1):
        cls = "sv" if s.ok else "sv bad"
        mark = "✓ verified" if s.ok else "✗ NOT verified"
        steps.append(
            f'<li><div class="sn">{i}</div><div class="sc">'
            f'<div class="st">{e(s.claim)}</div>'
            f'<div class="sb">{e(s.text)}</div>'
            f'<div class="{cls}">{mark}: {e(s.detail)}</div></div></li>'
        )
    chk = ""
    if report.known_ok is not None:
        chk = f'<div class="chk">✓ {e(report.known_detail)}</div>'
    fig = f'<div class="figbox">{figure_svg}</div>' if figure_svg else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Geometry from Words — {e(report.source)}</title><style>{_CSS}</style></head>
<body><div class="wrap">
<div class="h1">Geometry from words — solved, drawn, and checked</div>
<p class="sub">An AI proposes the solution; a deterministic checker confirms every
step before it is shown. Nothing here is merely asserted.</p>
<div class="card">
<span class="badge">{e(report.source)}</span>
<div class="prob"><div class="ru">{e(statement_ru)}</div>
<div class="en">{e(statement_en)}</div></div>
<div class="grid">
<div>{fig}</div>
<div>
<div class="ans"><div class="lab">Answer</div>
<div class="val">{e(answer_display)}</div>{chk}</div>
<ol class="steps">{''.join(steps)}</ol>
</div></div>
</div>
<div class="foot">{e(mode_note)} The reasoning is proposed by an AI; the checks are
done by ordinary deterministic code (no AI), and anyone can re-run them.</div>
</div></body></html>"""
