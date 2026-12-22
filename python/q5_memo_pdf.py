"""Create the two-page PDF from the editable Markdown memo."""
from pathlib import Path
import re
import os
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from PIL import ImageFont
from fontTools.ttLib import TTCollection

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/C"
WORK = ROOT / "outputs/q5"
WORK.mkdir(parents=True, exist_ok=True)
font_folder = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
fonts = {}
for name, filename in [("regular", "msyh.ttc"), ("bold", "msyhbd.ttc")]:
    source = TTCollection(font_folder / filename)
    path = WORK / (name + ".ttf")
    source.fonts[0].save(path)
    fonts[name] = path

plt.rcParams["pdf.fonttype"] = 42
WIDTH, HEIGHT = 595.28, 841.89
LEFT, RIGHT = 47, 548
TOP, BOTTOM = 792, 51


def wrap(text, style, size):
    font = ImageFont.truetype(str(fonts[style]), round(size * 4))
    tokens = re.findall(r"[A-Za-z0-9×²³⁴⁵⁶⁷⁸⁹⁰¹./%–-]+\s*|.", text)
    lines, line = [], ""
    for token in tokens:
        if font.getlength(line + token) / 4 > RIGHT - LEFT:
            lines.append(line)
            line = token.lstrip()
        else:
            line += token
    if line:
        lines.append(line)
    return lines


def draw_page(pdf, paragraphs, number):
    fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    y = TOP
    def draw(line, size, style, color, x=LEFT):
        digits = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
        line = re.sub(r"10([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda match: r"$10^{" + match[1].translate(digits) + "}$", line)
        ax.text(x/WIDTH, y/HEIGHT, line, va="top", ha="left", color=color,
                fontproperties=FontProperties(fname=str(fonts[style]), size=size))
    for p in paragraphs:
        if p == "---":
            ax.plot([LEFT/WIDTH, RIGHT/WIDTH], [y/HEIGHT, y/HEIGHT], color="#a7bcc5", lw=.65)
            y -= 9
            continue
        if p.startswith("# "):
            size, line_height, style, color = 17, 25, "bold", "#12485a"
            p = p[2:]
        elif p.startswith("## ") or p.startswith("### "):
            size, line_height, style, color = 12.3, 19, "bold", "#12485a"
            p = p.lstrip("#").strip()
            y -= 3
        else:
            size, line_height, style, color = 10.7, 16.5, "regular", "#222222"
        p = p.replace("**", "").strip()
        for line in wrap(p, style, size):
            draw(line, size, style, color)
            y -= line_height
        y -= 7
    if y < BOTTOM:
        raise ValueError(f"Page {number} overflow: {y:.1f}")
    y = 35
    draw("任务 C  |  政策备忘录", 9, "regular", "#55737c")
    draw(f"{number} / 2", 9, "regular", "#55737c", x=520)
    pdf.savefig(fig)
    plt.close(fig)



paragraphs = [line.strip() for line in (REPORT / "5_memo.md").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
split = next(i for i, line in enumerate(paragraphs) if line.startswith("### 三"))
with PdfPages(REPORT / "5_memo.pdf") as pdf:
    draw_page(pdf, paragraphs[:split], 1)
    draw_page(pdf, ["# 高校 AI 科研政策备忘录（续）"] + paragraphs[split:], 2)
