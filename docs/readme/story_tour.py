"""Build the five step-by-step guides and their standalone browser pages."""
import argparse
from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import shutil
from threading import Thread
from decision_room import INTERFACE, READING_ORDER, challenge, clue_image, evidence_table, native_choices

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "docs/project"
LANGS = {
    "en": {
        "tag": "en", "page": "tour.html", "guide": "scenarios.md", "other": "中文",
        "title": "Five privacy decisions with CountGuard", "project": "Project page",
        "intro": "All the patients are synthetic. The demo protects exact diagnosis counts below 10 and checks new answers against earlier releases.",
        "guide_intro": "Pick a reply and compare it with the recorded outcome. All five scenarios appear in the research film. The current local workbench runs S3 and S5.",
        "menu": "Choose a scenario", "back": "Previous step", "all": "Show all three", "next": "Next step",
        "screen": "See the source screen", "source_film": "Original research console", "source_workbench": "Current workbench",
        "role_film": "This role in the research film",
        "time": "Research film", "offline": "Download the step-by-step player", "paper": "Demo section, pp. 2–3",
        "timestamps": "Film chapters", "instructions": "To open the offline player, extract the ZIP and open tour.html. Each example also works on GitHub below.",
        "local": "Run the current workbench", "overview": "Overview", "cases": "Try five cases", "film": "Research film", "records": "Evidence",
    },
    "zh": {
        "tag": "zh-CN", "page": "tour.zh-CN.html", "guide": "scenarios.zh-CN.md", "other": "English",
        "title": "CountGuard · 五个隐私判断", "project": "项目首页",
        "intro": "这里用的都是合成患者数据。演示会隐藏不足 10 人的精确患病人数，还会检查新回答能否泄露先前隐藏的信息。",
        "guide_intro": "每道题都可以先作答，再看记录里发生了什么。五个场景都能在研究录像中看到。S3 和 S5 还可以在本地工作台亲手操作。",
        "menu": "选择场景", "back": "上一步", "all": "一次看完三步", "next": "下一步",
        "screen": "对照真实界面", "source_film": "原始研究控制台", "source_workbench": "当前工作台",
        "role_film": "研究录像中这个角色的出场时间",
        "time": "研究录像", "offline": "下载逐步演示", "paper": "论文第四节 · 演示场景",
        "timestamps": "录像时间索引", "instructions": "离线逐步演示下载后解压，打开 tour.zh-CN.html 即可。下方五个例子也可以直接在 GitHub 阅读。",
        "local": "运行当前工作台", "overview": "概览", "cases": "五个场景", "film": "研究录像", "records": "实验结果",
    },
}
EVIDENCE = {
    "s1": [("Figure 2a", "图 2a", "../../paper/icde/selected/fig_console_a.pdf")],
    "s2": [("Agent and replay in Section IV", "论文中的智能体重放", "../../paper/icde/main.pdf#page=2")],
    "s3": [("Both public replies", "两次公开答复", "../readme/console-record.json"),
           ("12-second recording", "12 秒实机演示", "README.md")],
    "s4": [("Prediction results in Figure 3", "图 3 的预测实验", "../../paper/icde/selected/fig3.pdf")],
    "s5": [("Full checker screen", "完整审核界面", "../../demo/assets/output-check.png"),
           ("Figure 2b", "图 2b", "../../paper/icde/fig_console_b.pdf")],
}


def slug(scene):
    return scene["id"] + "-" + scene["name"].lower().replace(" ", "-")


def credit(scene, lang):
    words = LANGS[lang]
    time = words["role_film" if scene["source"] == "workbench" else "time"]
    note = scene[lang].get("sourceNote", "")
    return (f'{words["source_" + scene["source"]]} · {time} {scene["time"]} ' + note).rstrip()


def screen(scene, lang):
    alt = escape(scene[lang]["alt"], quote=True)
    return f'<img src="assets/{scene["screen"]}" width="{scene["width"]}" alt="{alt}">'


def board(scene, lang):
    data = scene[lang]
    parts = [f'<div class="board"><h2 tabindex="-1">{escape(data["question"])}</h2>',
             f'<p class="setting">{escape(data["setting"])}</p><ol class="beats">']
    for i, ((label, value, detail), tone, cue) in enumerate(zip(data["steps"], scene["tones"], data["cues"], strict=True), 1):
        parts.append(f'<li class="beat" id="{scene["id"]}-{i}" tabindex="-1"><span class="label"><span class="number">{i}.</span> '
                     f'{escape(label)}</span><strong class="value {tone}">{escape(value)}</strong>'
                     f'<p class="detail">{escape(detail)}</p><p class="cue">{escape(cue)}</p></li>')
    parts.append(f'</ol>{evidence_table(scene, lang)}<p class="why">{escape(data["why"])}</p></div>')
    return "\n".join(parts)


def make_player(scenes, lang, other):
    words = LANGS[lang]
    ui = INTERFACE[lang]
    nav = "\n".join(f'<a href="#{s["id"]}"><span>{s["id"].upper()}</span> {escape(s["decision"][lang]["tab"])}'
                    f'<i class="done-mark" aria-hidden="true" hidden>✓</i></a>' for s in scenes)
    articles = []
    for s in scenes:
        articles.append(f'''<section class="scene" id="{s["id"]}" data-next-topic="{escape(s["decision"][lang]["nextTopic"], quote=True)}" aria-label="{s["id"].upper()} · {escape(s[lang]["short"])}">
{challenge(s, lang, words["guide"], slug(s), credit(s, lang))}
<details class="explanation"><summary>{ui["proof"]}</summary><div class="lesson">
{board(s, lang)}
<div class="controls"><span class="progress" role="status"></span><nav class="steps-nav" aria-label="{escape(s[lang]["question"])}">
<a class="back">{words["back"]}</a><a class="all-steps">{words["all"]}</a><a class="next">{words["next"]}</a></nav></div>
</div></details></section>''')
    return f'''<!doctype html>
<html lang="{words["tag"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(words["intro"], quote=True)}">
<title>{ui["title"]}</title><link rel="icon" href="assets/countguard-mark.svg">
<link rel="stylesheet" href="assets/scenario-reader.css"><link rel="stylesheet" href="assets/decision-room.css">
<link rel="stylesheet" href="assets/publication.css">
<script defer src="assets/scenario-reader.js"></script></head><body><main class="tour-main">
<header class="pub-nav"><a class="identity" href="index.html"><img src="assets/countguard-mark.svg" width="24" height="24" alt="">CountGuard</a>
<nav class="links" aria-label="{'项目导航' if lang == 'zh' else 'Project'}">
<a href="index.html">{words["overview"]}</a><a href="{words["page"]}#s3" aria-current="page">{words["cases"]}</a>
<a href="watch.html">{words["film"]}</a><a href="evidence.html">{words["records"]}</a>
<a href="{other["page"]}" hreflang="{other["tag"]}" lang="{other["tag"]}">{words["other"]}</a></nav></header>
<h1 class="reader-title">{ui["section"]}</h1>
<div class="case-rail"><span class="attempts-wrap"><span class="attempts" hidden></span>
<button type="button" class="restart" hidden>{'重玩' if lang == 'zh' else 'Restart'}</button></span>
<nav class="scene-nav" aria-label="{words["menu"]}">{nav}</nav>
</div>
{chr(10).join(articles)}
</main></body></html>
'''


def picture(scene, lang, prefix=""):
    data = scene[lang]
    alt = escape(" ".join([data["question"], " · ".join(step[1] for step in data["steps"]), data["why"]]), quote=True)
    path = f'{prefix}assets/walkthroughs/{scene["id"]}-{lang}'
    return (f'<picture>\n  <source media="(max-width:760px)" srcset="{path}-phone.webp">\n'
            f'  <img src="{path}-wide.webp" width="100%" alt="{alt}">\n</picture>')


def make_guide(scenes, lang, other):
    words = LANGS[lang]
    links = [f'[{words["other"]}]({other["guide"]})', f'[{words["paper"]}](../../paper/icde/main.pdf#page=2)',
             f'[{words["timestamps"]}](../../paper/video/README.md)', f'[{words["offline"]}](countguard-site.zip?raw=1)']
    parts = ["# " + words["title"], " · ".join(links), words["intro"] + " " + words["guide_intro"],
             " · ".join(f'[{s["id"].upper()} {s[lang]["short"]}](#{slug(s)})' for s in scenes)]
    for i, s in enumerate(scenes):
        data = s[lang]
        steps = "\n".join(f'{i}. **{label}**　{detail}' if lang == "zh" else f'{i}. **{label}.** {detail}'
                          for i, (label, _, detail) in enumerate(data["steps"], 1))
        evidence = " · ".join(f'[{zh if lang == "zh" else en}]({url})' for en, zh, url in EVIDENCE[s["id"]])
        play = s["decision"][lang]
        parts.extend([f'## {s["id"].upper()}. {s["name"]}', f'**{play["title"]}** {play["setup"]}', clue_image(s, lang),
                      INTERFACE[lang]["start"], native_choices(s, lang),
                      f'<details>\n<summary>{"看三步讲解" if lang == "zh" else "Read the three steps"}</summary>\n\n'
                      + picture(s, lang) + "\n\n" + steps + "\n\n" + data["why"] + "\n\n</details>",
                      f'<details>\n<summary>{INTERFACE[lang][s["source"]]}</summary>\n\n{screen(s, lang)}\n\n'
                      f'*{credit(s, lang)}* · [{words["timestamps"]}](../../paper/video/README.md#{s["id"]}) · {evidence}\n\n</details>'])
        if i + 1 < len(scenes):
            following = scenes[i + 1]
            parts.append(f'[{INTERFACE[lang]["next"]} · {following["id"].upper()} {following["decision"][lang]["nextTopic"]}](#{slug(following)})')
    parts.append(words["instructions"] + f' [{words["offline"]}](countguard-site.zip?raw=1) · [{words["local"]}](../../demo/README.md)')
    return "\n\n".join(parts) + "\n"


def make_home_section(scenes):
    lines = ["## Walk through all five demos",
             "Start with the analyst’s total (S3), then check the same request in the audit log (S5). The remaining cases compare rules and examine what an AI agent or a visitor can infer. "
             "[English casebook](docs/project/scenarios.md) · [中文版](docs/project/scenarios.zh-CN.md)"]
    for s in scenes:
        data = s["decision"]["en"]
        if s["id"] == "s3":
            lines.append('[S3 · Return to the opening decision](#opening-decision)')
            continue
        lines.append(f'<details>\n<summary><strong>{s["id"].upper()} · {escape(s["name"])}</strong> — {escape(data["title"])}</summary>\n\n'
                     + data["setup"] + "\n\n" + clue_image(s, "en", "docs/project/") + "\n\n" + native_choices(s, "en", "docs/project/")
                     + f'\n\n[Three-step explanation and original screen](docs/project/scenarios.md#{slug(s)})\n\n</details>')
    f = ROOT / "README.md"
    start, end = "<!-- five-demos -->", "<!-- /five-demos -->"
    before, rest = f.read_text(encoding="utf-8").split(start)
    _, after = rest.split(end)
    old, rest = before.split("<!-- first-decision -->")
    _, tail = rest.split("<!-- /first-decision -->")
    first = next(scene for scene in scenes if scene["id"] == "s3")
    data = first["decision"]["en"]
    cover = ['<a name="opening-decision"></a>', f'## {data["title"]}', data["setup"] + " All patients in the demo are synthetic.",
             INTERFACE["en"]["start"], native_choices(first, "en", "docs/project/"),
             "[Next · Read the audit entry for the same request](docs/project/scenarios.md#s5-output-check) · [用中文做这道题](docs/project/scenarios.zh-CN.md#s3-routine-task)"]
    before = old + "<!-- first-decision -->\n\n" + "\n\n".join(cover) + "\n\n<!-- /first-decision -->" + tail
    f.write_text(before + start + "\n\n" + "\n\n".join(lines) + "\n\n" + end + after, encoding="utf-8")


def export_figures(scenes):
    from PIL import Image
    from playwright.sync_api import sync_playwright

    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    dest = PROJECT / "assets/walkthroughs"
    dest.mkdir(exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=PROJECT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw, pw.chromium.launch(executable_path=shutil.which("chromium")) as browser:
                for lang, words in LANGS.items():
                    for size, width in (("wide", 920), ("phone", 382)):
                        page = browser.new_page(viewport={"width": width, "height": 850}, device_scale_factor=2,
                                                color_scheme="light", reduced_motion="reduce")
                        page.route("**/scenario-reader.js", lambda route: route.fulfill(content_type="text/javascript", body=""))
                        page.goto(f'http://127.0.0.1:{server.server_port}/{words["page"]}')
                        page.add_style_tag(content="main{max-width:none;padding:0} .scene{margin:0}")
                        page.evaluate("document.documentElement.classList.add('plate')")
                        page.locator(".explanation").evaluate_all("items => items.forEach(item => item.open = true)")
                        page.evaluate("document.fonts.ready")
                        for s in scenes:
                            target = page.locator(f'#{s["id"]} .board')
                            pixels = target.screenshot(animations="disabled")
                            with Image.open(BytesIO(pixels)) as im:
                                im.convert("RGB").save(dest / f'{s["id"]}-{lang}-{size}.webp', "WEBP", lossless=True)
                            if size == "wide":
                                clue = page.locator(f'#{s["id"]} .clue')
                                with Image.open(BytesIO(clue.screenshot(animations="disabled"))) as im:
                                    im.convert("RGB").save(dest / f'{s["id"]}-{lang}-clue.webp', "WEBP", lossless=True)
                        page.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", action="store_true", help="also render desktop and phone illustrations")
    args = parser.parse_args()
    stories = json.loads((PROJECT / "tour-stories.json").read_text(encoding="utf-8"))
    decisions = json.loads((PROJECT / "tour-decisions.json").read_text(encoding="utf-8"))
    for story in stories:
        story["decision"] = decisions[story["id"]]
    stories = sorted(stories, key=lambda story: READING_ORDER.index(story["id"]))
    for language, copy in LANGS.items():
        alternate = LANGS["zh" if language == "en" else "en"]
        (PROJECT / copy["page"]).write_text(make_player(stories, language, alternate), encoding="utf-8")
        (PROJECT / copy["guide"]).write_text(make_guide(stories, language, alternate), encoding="utf-8")
    make_home_section(stories)
    if args.figures:
        export_figures(stories)
