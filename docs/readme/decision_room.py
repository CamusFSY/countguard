"""Render the five recorded decisions for the web player and GitHub Markdown."""
from html import escape

INTERFACE = {
    "en": {
        "title": "CountGuard · Five privacy decisions",
        "section": "Privacy decisions", "choose": "Choose your answer", "proof": "Walk through the evidence",
        "next": "Try another case", "share": "Copy question link", "link": "Public question link",
        "copied": "Question link copied", "source": "Synthetic patient data",
        "start": "Pick an answer to see the recorded result.",
    },
    "zh": {
        "title": "CountGuard · 五个隐私判断",
        "section": "隐私判断", "choose": "你会怎么选？", "proof": "看三步讲解和界面截图",
        "next": "再试一题", "share": "复制本题链接", "link": "本题的公开链接",
        "copied": "已复制本题链接", "source": "合成患者数据",
        "start": "选一个答案，就能对照实际结果。",
    },
}


def art(scene, lang):
    """One clue per case. The width of a hidden field never encodes its count."""
    key = scene["id"]
    data = scene["decision"][lang]
    name, *a = map(escape, data["art"])
    def reveal(prompt):
        return (f'<span class="art-prompt">{prompt}</span>'
                f'<span class="art-result">{escape(data["revealed"])}</span>')
    if key == "s1":
        content = f'''<div class="overlap"><i></i><i></i><b>{a[2]}</b></div>
<div class="art-pair"><span class="legend-a">{a[0]}</span><span class="legend-b">{a[1]}</span></div>
<p class="art-foot">{reveal(a[3])}</p>'''
    elif key == "s2":
        content = f'''<div class="records"><div><span>{a[0]}</span><b>{a[1]}</b><em>{a[2]}</em></div>
<div><span>{a[3]}</span><b>{a[4]}</b><em class="pending">{reveal(a[5] + ' ?')}</em></div></div>'''
    elif key == "s3":
        content = f'''<div class="decades"><div><span>{a[0]}</span><strong class="big-count">12</strong><small>{a[2]}</small></div>
<div><span>{a[1]}</span><i class="mask" aria-hidden="true"></i><small>{a[3]}</small></div></div>
<div class="art-ledger"><span>{a[4]}</span><b>{reveal(a[5] + ' ?')}</b></div>'''
    elif key == "s4":
        content = f'''<div class="status-line"><span>{a[0]}</span><b class="stamp">{a[1]}</b></div>
<div class="prediction"><span>{a[3]}</span><strong>{a[2]}</strong></div>
<div class="art-ledger"><span>{a[4]}</span><b>{reveal('?')}</b></div>'''
    else:
        content = f'''<div class="group-count"><span>{reveal(a[0])}</span><strong class="big-count">363</strong>
<small>{a[1]}</small></div><div class="art-ledger"><span>{a[2]}</span><b class="stamp">{a[3]}</b></div>'''
    return f'''<figure class="clue" role="img" aria-label="{escape(data["alt"], quote=True)}" data-result="{escape(data["revealed"], quote=True)}">
<div class="art-title"><span>{name}</span><span class="art-index">{key.upper()}</span></div>{content}</figure>'''


def native_choices(scene, lang):
    data = scene["decision"][lang]
    return "\n\n".join(
        f'<details>\n<summary>{escape(label)}</summary>\n\n**{head}** {data["result"]}\n\n</details>'
        for label, head in zip(data["choices"], data["heads"], strict=True)
    )


def clue_image(scene, lang, prefix=""):
    data = scene["decision"][lang]
    return (f'<img src="{prefix}assets/walkthroughs/{scene["id"]}-{lang}-clue.webp" '
            f'width="552" alt="{escape(data["alt"], quote=True)}">')


def challenge(scene, lang, guide, anchor, next_id):
    data = scene["decision"][lang]
    ui = INTERFACE[lang]
    sid = scene["id"]
    choices = []
    fallback = []
    for i, (label, head) in enumerate(zip(data["choices"], data["heads"], strict=True)):
        choices.append(f'<button type="button" class="pick" data-pick="{i}" '
                       f'data-head="{escape(head, quote=True)}" aria-pressed="false">{escape(label)}</button>')
        fallback.append(f'<details name="fallback-{sid}"><summary>{escape(label)}</summary>'
                        f'<p><strong>{escape(head)}</strong> {escape(data["result"])}</p></details>')
    share_url = f'https://github.com/CamusFSY/countguard/blob/main/docs/project/{guide}#{anchor}'
    heading = escape(data["title"])
    if lang == "zh":
        first, rest = heading.split("，", 1)
        heading = f'<span>{first}，</span><span>{rest}</span>'
    return f'''<div class="challenge" data-correct="{scene["decision"]["correct"]}">
<div class="case-intro"><p class="case-role"><span>{sid.upper()}</span> {escape(scene["name"] if lang == "en" else data["tab"])}</p>
<h2 id="q-{sid}" tabindex="-1">{heading}</h2>
<p class="setup">{escape(data["setup"])}</p></div>
{art(scene, lang)}
<div class="decision-actions"><fieldset class="picks"><legend>{ui["choose"]}</legend>{''.join(choices)}</fieldset>
<div class="fallback-picks"><p>{ui["start"]}</p>{''.join(fallback)}</div>
<div class="feedback" role="status" aria-live="polite" aria-atomic="true"></div>
<template class="outcome">{escape(data["result"])}</template>
<a class="next-case" href="#{next_id}" hidden><span class="case-action-label">{ui["next"]}</span> <span aria-hidden="true">→</span></a></div></div>
<div class="case-meta"><span class="data-note">{ui["source"]}</span><span class="share-tools">
<a class="public-link" href="{share_url}">{ui["link"]}</a>
<button class="copy" data-copied="{ui["copied"]}" type="button" hidden>{ui["share"]}</button>
<span class="copy-status" role="status"></span></span></div>'''
