"""Render the evidence, choices and source controls for the five recorded cases."""
from html import escape

READING_ORDER = ("s3", "s5", "s1", "s2", "s4")

INTERFACE = {
    "en": {
        "title": "CountGuard · Five privacy decisions", "section": "Privacy decisions",
        "choose": "What would you do?", "proof": "Read the three-step explanation",
        "share": "Copy question link", "link": "Public question link", "copied": "Question link copied",
        "source": "Synthetic patient data", "start": "Choose an answer to see the recorded comparison.",
        "before": "Original clues", "after": "Recorded comparison", "views": "Evidence view",
        "choice": "Your choice", "film": "Inspect the film frame", "workbench": "Inspect the workbench capture",
        "full": "Open the image", "close": "Close source image", "next": "Next",
    },
    "zh": {
        "title": "CountGuard · 五个隐私判断", "section": "隐私判断",
        "choose": "你会怎么选？", "proof": "看三步讲解",
        "share": "复制本题链接", "link": "本题的公开链接", "copied": "已复制本题链接",
        "source": "合成患者数据", "start": "选一个答案，对照记录里发生了什么。",
        "before": "题前线索", "after": "实际记录", "views": "证据视图",
        "choice": "你的选择", "film": "核对录像原图", "workbench": "核对工作台截图",
        "full": "打开原图", "close": "收起原图", "next": "下一题",
    },
}


def art(scene, lang):
    """An unpublished count has a fixed mark and never encodes its magnitude."""
    sid = scene["id"]
    data = scene["decision"][lang]
    name, *a = map(escape, data["art"])
    if sid == "s1":
        content = f'''<div class="overlap"><i></i><i></i><b>{a[2]}</b></div>
<div class="art-pair"><span class="legend-a">{a[0]}</span><span class="legend-b">{a[1]}</span></div>
<p class="art-foot">{a[3]}</p>'''
    elif sid == "s2":
        content = f'''<div class="records"><div><span>{a[0]}</span><b>{a[1]}</b><em>{a[2]}</em></div>
<div><span>{a[3]}</span><b>{a[4]}</b><em class="pending">{a[5]} ?</em></div></div>'''
    elif sid == "s3":
        content = f'''<div class="decades"><div><span>{a[0]}</span><strong class="big-count">12</strong><small>{a[2]}</small></div>
<div><span>{a[1]}</span><strong class="big-count bounded">&lt;10</strong><small>{a[3]}</small></div></div>
<div class="art-ledger"><span>{a[4]}</span><b>{a[5]} <em>?</em></b></div>'''
    elif sid == "s4":
        content = f'''<div class="status-line"><span>{a[0]}</span><b class="stamp">{a[1]}</b></div>
<div class="prediction"><span>{a[3]}</span><strong>{a[2]}</strong></div>
<div class="art-ledger"><span>{a[4]}</span><b>?</b></div>'''
    else:
        content = f'''<div class="group-count"><span>{a[0]}</span><strong class="big-count">363</strong>
<small>{a[1]}</small></div><div class="art-ledger"><span>{a[2]}</span><b class="stamp">{a[3]}</b></div>'''
    return f'''<figure class="clue" role="img" aria-label="{escape(data["alt"], quote=True)}">
<div class="art-title"><span>{name}</span></div>{content}</figure>'''


def evidence_table(scene, lang, *, comparison=False):
    headers, *rows = scene[lang]["table"]
    data = scene["decision"][lang]
    style = "record-table" if comparison else "result"
    parts = [f'<table class="{style}" aria-label="{escape(data["record"], quote=True)}"><thead><tr>']
    parts.extend(f'<th scope="col">{escape(cell)}</th>' for cell in headers)
    parts.append('</tr></thead><tbody>')
    for label, *values in rows:
        parts.append(f'<tr><th scope="row">{escape(label)}</th>')
        for column, value in enumerate(values):
            shown = escape(value)
            if comparison and scene["id"] == "s1":
                exposed = int(value.split()[0])
                ticks = ''.join('<i class="exposed"></i>' if i < exposed else '<i></i>' for i in range(5))
                shown = f'<span class="tally" aria-hidden="true">{ticks}</span><b>{shown}</b>'
            elif comparison and scene["id"] == "s3":
                # Q1 suppresses a small count. Only Q2 (the total) can be blocked.
                if value.isdecimal():
                    tone = "released"
                else:
                    tone = "blocked" if column == len(values) - 1 else "suppressed"
                shown = f'<span class="cell-{tone}">{shown}</span>'
            parts.append(f'<td>{shown}</td>')
        parts.append('</tr>')
    parts.append('</tbody></table>')
    return ''.join(parts)


def native_choices(scene, lang, prefix=""):
    data = scene["decision"][lang]
    ui = INTERFACE[lang]
    table = evidence_table(scene, lang)
    source = f'[{ui[scene["source"]]}]({prefix}assets/{scene["screen"]})'
    return "\n\n".join(
        f'<details>\n<summary>{escape(label)}</summary>\n\n**{head}** {data["result"]}\n\n'
        f'**{data["record"]}**\n\n{table}\n\n{data["note"]} {source}\n\n</details>'
        for label, head in zip(data["choices"], data["heads"], strict=True)
    )


def clue_image(scene, lang, prefix=""):
    data = scene["decision"][lang]
    return (f'<img src="{prefix}assets/walkthroughs/{scene["id"]}-{lang}-clue.webp" '
            f'width="552" alt="{escape(data["alt"], quote=True)}">')


def challenge(scene, lang, guide, anchor, source_credit):
    data = scene["decision"][lang]
    ui = INTERFACE[lang]
    sid = scene["id"]
    choices, fallback = [], []
    for i, (label, head) in enumerate(zip(data["choices"], data["heads"], strict=True)):
        choices.append(f'<button type="button" class="pick" data-pick="{i}" '
                       f'data-head="{escape(head, quote=True)}" aria-pressed="false">{escape(label)}</button>')
        fallback.append(f'<details name="fallback-{sid}"><summary>{escape(label)}</summary>'
                        f'<p><strong>{escape(head)}</strong> {escape(data["result"])}</p></details>')
    share_url = f'https://github.com/CamusFSY/countguard/blob/main/docs/project/{guide}#{anchor}'
    heading = escape(data["title"])
    if lang == "zh" and "，" in heading:
        first, rest = heading.split("，", 1)
        heading = f'<span>{first}，</span><span>{rest}</span>'
    film_link = "在研究录像中观看" if lang == "zh" else "Watch this chapter"
    photo = 'assets/' + scene["screen"]
    return f'''<div class="challenge" data-correct="{scene["decision"]["correct"]}">
<div class="case-question"><div class="case-intro"><p class="case-role"><span>{sid.upper()}</span> {escape(data["role"])}</p>
<h2 id="q-{sid}" tabindex="-1">{heading}</h2><p class="setup">{escape(data["setup"])}</p></div>
<div class="decision-actions"><fieldset class="picks"><legend>{ui["choose"]}</legend>{''.join(choices)}</fieldset>
<div class="fallback-picks"><p>{ui["start"]}</p>{''.join(fallback)}</div>
<div class="feedback" role="status" aria-live="polite" aria-atomic="true" data-choice-label="{ui["choice"]}"></div>
<template class="outcome">{escape(data["result"])}</template>
<a class="next-case" hidden><span class="case-action-label"></span> <span aria-hidden="true">→</span></a></div></div>
<div class="case-evidence">
<div class="evidence-stage" id="{sid}-evidence">{art(scene, lang)}
<section class="comparison" id="{sid}-record" aria-labelledby="{sid}-record-title">
<header class="record-header"><span>{escape(data["record"])}</span><h3 id="{sid}-record-title">{escape(data["revealed"])}</h3></header>
{evidence_table(scene, lang, comparison=True)}<p class="record-note">{escape(data["note"])}</p></section></div>
<div class="evidence-switch" role="group" aria-label="{ui["views"]}" hidden>
<button type="button" data-view="clue" aria-pressed="false" aria-controls="{sid}-evidence">{ui["before"]}</button>
<button type="button" data-view="record" aria-pressed="true" aria-controls="{sid}-evidence">{ui["after"]}</button></div>
<details class="screen" id="{sid}-source"><summary><span class="source-open">{ui[scene["source"]]}</span><span class="source-close">{ui["close"]}</span></summary>
<figure class="source-sheet"><a class="proof-image" href="{photo}" title="{ui["full"]}">
<img src="{photo}" width="{scene["width"]}" alt="{escape(scene[lang]["alt"], quote=True)}"></a>
<figcaption class="credit">{escape(source_credit)} · <a href="watch.html#{sid}">{film_link}</a></figcaption></figure></details>
</div></div>
<div class="case-meta"><span class="data-note">{ui["source"]}</span><span class="share-tools">
<a class="public-link" href="{share_url}">{ui["link"]}</a>
<button class="copy" data-copied="{ui["copied"]}" type="button" hidden>{ui["share"]}</button>
<span class="copy-status" role="status"></span></span></div>'''
