from html import escape
from pathlib import Path
import json
D=Path(__file__).resolve().parent
copy=json.loads((D/'copy.json').read_text())
w=lambda key: escape(copy[key])
def markup(key,tag='p'): return f'<{tag}>{w(key)}</{tag}>'
def copy_link(key,fragment): return f'<li><a href="https://arxiv.org/html/2611.28596v1#{fragment}">{w(key)}</a></li>'
rows=''.join(f'<tr><th scope="row">{w(k)}</th><td id="opt-{k}"></td><td id="ind-{k}"></td></tr>'
             for k in ('each','total','hold','backlog','ship','cost'))
out=f'''<!doctype html>
<html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{w("title")}</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%231e4035'/%3E%3Cpath d='M8 8h7v16H8zm9 0h7v16h-7z' fill='%23fff'/%3E%3C/svg%3E">
<style>
:root {{color-scheme:light; font-family:system-ui,sans-serif; color:#152727; background:#f5f8f6}}
* {{box-sizing:border-box}}
body {{margin:0}} main {{max-width:51rem;padding:1rem;margin:auto}}
section {{border:1px solid #c7d4cc;background:white;border-radius:.85rem;padding:clamp(.75rem,3vw,1.4rem);margin:1rem 0}}
h1 {{font-size:clamp(1.55rem,5vw,2.4rem);line-height:1.25}}
h2 {{font-size:1.25rem;margin-top:0}} p,li {{line-height:1.65}}
label {{display:block;font-weight:700}} input[type=range] {{display:block; width:100%;min-height:2.5rem; accent-color:#17654c}}
output {{display:block;font-size:1.65rem;font-variant-numeric:tabular-nums}}
.buttons {{display:flex;flex-wrap:wrap;gap:.35rem;margin:.5rem 0}}
button {{border:1px solid #668478;background:#f2f9f4;color:#152727;border-radius:.42rem;padding:.5rem .75rem;min-height:44px;font:inherit}}
button[aria-pressed=true] {{background:#17654c;color:#fff}}
:focus-visible {{outline:3px solid #a44407;outline-offset:2px}}
table {{width:100%;border-collapse:collapse;table-layout:fixed;margin:1rem 0}}
th,td {{border-bottom:1px solid #d9e3dc;padding:.55rem .3rem;text-align:right;overflow-wrap:anywhere}}
tr>th:first-child {{text-align:left;width:39%}}
td {{font-variant-numeric:tabular-nums}} tr:last-child {{font-weight:bold}}
a {{color:#145538}} #summary {{font-weight:bold}}
</style>
<main>{markup("title","h1")}{markup("intro")}
<noscript>{markup("js")}</noscript>
<section aria-labelledby="toy"><h2 id="toy">{w("toy")}</h2>{markup("conditions")}
<label for="ell">{w("control")}</label><output id="chosen" for="ell">2.5</output>
<input id="ell" type="range" min="0" max="5" step="0.1" value="2.5">
<div class="buttons"><button type="button" data-cost="0">{w("zero")}</button><button type="button" data-cost="2.5">{w("mid")}</button><button type="button" data-cost="5">{w("high")}</button></div>
<table><thead><tr><th scope="col">{w("metric")}</th><th scope="col">{w("optimal")}</th><th scope="col">{w("ind")}</th></tr></thead><tbody>{rows}</tbody></table>
<p id="summary" aria-live="polite"></p><p id="boundary"></p>{markup("note")}
</section>
<section aria-labelledby="route"><h2 id="route">{w("route")}</h2>{markup("routeIntro")}
<div class="buttons"><button type="button" id="nearest" aria-pressed="true">{w("nearest")}</button><button type="button" id="best" aria-pressed="false">{w("best")}</button></div>
<div aria-live="polite"><ul id="route-list"></ul><p id="route-total"></p></div>{markup("routeLesson")}
</section>
<section aria-labelledby="paper"><h2 id="paper">{w("paper")}</h2>{markup("paperText")}
<ul>{copy_link("modelLink","S2")}{copy_link("formulaLink","S3")}{copy_link("methodLink","S4")}{copy_link("testsLink","S5.T2")}</ul></section>
</main>
<script type="application/json" id="copy-data">{json.dumps(copy,ensure_ascii=False).replace('<',chr(92)+'u003c')}</script>
<script>{(D/'model.js').read_text()}</script>
<script>{(D/'interactive.js').read_text()}</script>
</html>
'''
(D/'interactive.html').write_text(out)
