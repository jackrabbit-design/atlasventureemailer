#!/usr/bin/env python3
"""Builds the Atlas Venture 2026 Year-End Newsletter as Outlook-safe HTML.
Usage: build.py <out_dir> [image_base]
Writes atlas-2026-ye-newsletter.html (images from image_base, default "images/")
and preview.html (local images inlined as base64 so it opens anywhere).
"""
import sys, os, base64, html, re

OUT = sys.argv[1]
IMG_BASE = sys.argv[2] if len(sys.argv) > 2 else "images/"
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")

CDN = "https://atlasventure.com/wp-content/uploads/"  # site originals (exactdn serves bot checks to mail apps)
NAVY = "#050E19"; NAVY2 = "#172537"; CYAN = "#02B5DD"; INK = "#0B1622"; GREY = "#5B6573"; LINE = "#E3E7EC"
FONT = "Helvetica,Arial,sans-serif"
W = 680          # email width
PAD = 40         # side padding inside cards
INNER = W - 2 * PAD  # 600

def e(s): return html.escape(s, quote=True)

# All images now live on the Atlas website (uploaded by Kristen, Dec 2026)
SITE = CDN + "2026/12/"
def local(name): return SITE + name
# Files not yet uploaded to atlasventure.com: served from the Jackrabbit GitHub repo until Kristen uploads them.
GH = "https://raw.githubusercontent.com/jackrabbit-design/atlasventureemailer/main/2026-year-end/images/"
def temp(name): return GH + name

def logo(key, size="300"):
    L = {
        "dayone": "2023/08/DayOneBio", "kailera": "2024/09/Kailera-Logo-web2", "kymera": "2023/08/Kymera",
        "obsidian": "2023/08/Obsidian", "remix": "2023/08/RemixTx", "caldera": "2026/01/Caldera-Final-Logo-Full-Color-RGB-web",
        "disc": "2026/01/Disc-logo-new-web", "dyne": "2023/08/DyneLogo", "aavantgarde": "2024/01/Aavangarde-resized",
        "ethyreal": "2026/06/Ethyreal-logo-web", "lifordi": "2024/01/Lifordi-logo-resized", "q32": "2023/08/Q32BIO",
        "affinia": "2023/08/AffiniaTM", "diagonal": "2024/04/Untitled-design-11-1", "k36": "2023/08/K36",
        "kinaset": "2023/08/Kinaset", "korro": "2023/08/Korro", "trace": "2024/11/trace_logo_primary_rgb_darkblue_web",
        "triana": "2023/08/TRIANA_ID_BIO", "triveni": "2023/10/Triveni-Bio-1", "vima": "2025/05/Vima-logo-web",
        "matchpoint": "2023/08/Matchpoint", "ursa": None, "antares": "2025/06/Antares-logo-web",
    }
    if key == "rectify":  # placeholder until we have the logo link
        return temp("rectify-placeholder.png")
    if key == "calixis":
        return "https://calixisbio.com/assets/img/logo-main.png"
    if key == "ursa":  # URSA (pending Jan 7 stealth exit): bare wordmark on atlasventure.com
        return SITE + "UrsaLogo-Blue.png"
    p = L[key]
    ext = ".jpg" if ("web" in p and "resized" not in p) else ".png"
    if size == "full":
        return CDN + p + ext
    return CDN + p + "-300x200" + ext

def headshot(path):
    return CDN + path

# ---------- building blocks ----------
def spacer(h, bg=None):
    b = f' bgcolor="{bg}"' if bg else ""
    return f'<tr><td height="{h}"{b} style="height:{h}px;line-height:{h}px;font-size:1px;mso-line-height-rule:exactly;">&nbsp;</td></tr>'

def p(text, size=14, color=INK, weight="normal", align="left", lh=None, extra=""):
    lh = lh or int(size * 1.45)
    fw = "" if weight == "normal" else f"font-weight:{weight};"
    ta = "" if align == "left" else f"text-align:{align};"
    return (f'<p style="margin:0;font-family:{FONT};font-size:{size}px;line-height:{lh}px;color:{color};'
            f'{fw}{ta}{extra}">{text}</p>')

def a(href, text, color=INK, underline=False, weight="inherit"):
    deco = "underline" if underline else "none"
    fw = "" if weight == "inherit" else f"font-weight:{weight};"
    return f'<a href="{e(href)}" style="color:{color};text-decoration:{deco};{fw}">{text}</a>'

def img(src, w, h=None, alt="", style=""):
    hh = f' height="{h}"' if h else ""
    hs = f"height:{h}px;" if h else "height:auto;"
    return (f'<img src="{e(src)}" width="{w}"{hh} alt="{e(alt)}" border="0" '
            f'style="display:block;border:0;{style}">')

def linked_img(href, src, w, h=None, alt="", style=""):
    return f'<a href="{e(href)}" style="text-decoration:none;">{img(src, w, h, alt, style)}</a>'

def section_title(first, second, on_dark=False, cyan_first=False):
    c_main = "#FFFFFF" if on_dark else INK
    a1 = CYAN if cyan_first else c_main
    a2 = c_main if cyan_first else CYAN
    return p(f'<span style="color:{a1};">{first}</span> <span style="color:{a2};">{second}</span>',
             size=38, lh=46, color=c_main, extra="letter-spacing:-0.5px;")

def sub_head(text, on_dark=False, size=17):
    return p(text, size=size, weight="bold", color="#FFFFFF" if on_dark else INK)

def big_stat(num, label_html, on_dark=False):
    c = "#FFFFFF" if on_dark else INK
    return (f'<table cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td valign="middle" style="font-family:{FONT};font-size:52px;line-height:52px;color:{CYAN};padding-right:12px;mso-line-height-rule:exactly;">{num}</td>'
            f'<td valign="middle" style="font-family:{FONT};font-size:16px;line-height:21px;color:{c};mso-line-height-rule:exactly;">{label_html}</td>'
            f'</tr></table>')

def card(inner_rows, bg="#FFFFFF", top_radius=True):
    r = "border-radius:18px 18px 0 0;" if top_radius else ""
    return (f'<tr><td bgcolor="{bg}" style="background-color:{bg};{r}padding:44px {PAD}px 48px {PAD}px;">'
            f'<table width="{INNER}" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:{INNER}px;">'
            + "".join(inner_rows) + '</table></td></tr>')

def row(html_):
    return f'<tr><td>{html_}</td></tr>'

def grid(cells, cols, cell_w, gap=12, center_last=True, bordered=True, bg="#FFFFFF", pad="14px 10px", vgap=None):
    """cells: list of html strings. Builds rows of `cols` equal cells; last short row centred."""
    out = []
    for i in range(0, len(cells), cols):
        chunk = cells[i:i + cols]
        tds = []
        for j, c in enumerate(chunk):
            border = f"border:1px solid {LINE};border-radius:12px;" if bordered else ""
            tds.append(f'<td width="{cell_w}" valign="top" align="center" bgcolor="{bg}" '
                       f'style="width:{cell_w}px;background-color:{bg};{border}padding:{pad};">{c}</td>')
            if j < len(chunk) - 1:
                tds.append(f'<td width="{gap}" style="width:{gap}px;font-size:1px;">&nbsp;</td>')
        tbl = (f'<table align="center" cellpadding="0" cellspacing="0" border="0" style="margin:0 auto;">'
               f'<tr>{"".join(tds)}</tr></table>')
        out.append(row(tbl))
        if i + cols < len(cells):
            out.append(spacer(vgap or gap))
    return "".join(out)

def logo_cell(href, src, alt, w=150, h=100):
    if "calixisbio.com" in src:  # bare wordmark, not an Atlas 3:2 tile: keep its own proportions
        lw = int(w * 0.62); lh = int(lw * 32 / 114); pad = (h - lh) // 2
        return (f'<table width="{w}" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td height="{h}" align="center" valign="middle" style="height:{h}px;">{linked_img(href, src, lw, lh, alt)}</td></tr></table>')
    if "UrsaLogo-Blue" in src:  # bare 2500x600 wordmark, not a 3:2 tile
        lw = int(w * 0.73); lh = round(lw * 600 / 2500)
        return (f'<table width="{w}" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td height="{h}" align="center" valign="middle" style="height:{h}px;">{linked_img(href, src, lw, lh, alt)}</td></tr></table>')
    return linked_img(href, src, w, h, alt)

def logo_box(items, cols=4, w=None, bg="#FFFFFF", lines=True, pattern=None, lw=132, lh=88):
    """Logos in one rounded white box. lines=True: split by thin lines and a short last row spreads
    across the full width (2025 Figma grid). lines=False: no lines, short last row centred."""
    w = w or INNER
    rows = []
    pattern = pattern or [cols] * -(-len(items) // cols)  # logos per row, e.g. [3, 3, 2, 2]
    starts = [sum(pattern[:k]) for k in range(len(pattern))]
    for r, (i, n_row) in enumerate(zip(starts, pattern)):
        chunk = items[i:i + n_row]
        cw = (w // len(chunk)) if lines else ((w - 2) // cols)
        tds = []
        for j, (k, n, h) in enumerate(chunk):
            bl = f"border-left:1px solid {LINE};" if (j and lines) else ""
            tds.append(f'<td width="{cw}" align="center" valign="middle" style="width:{cw}px;{bl}padding:8px 0;">'
                       f'<table align="center" cellpadding="0" cellspacing="0" border="0" style="margin:0 auto;"><tr><td>'
                       f'{logo_cell(h, logo(k), n, lw, lh)}</td></tr></table></td>')
        bt = f"border-top:1px solid {LINE};" if (r and lines) else ""
        inner_w = "100%" if lines else str(cw * len(chunk))
        rows.append(f'<tr><td align="center" style="{bt}"><table width="{inner_w}" align="center" cellpadding="0" cellspacing="0" border="0" style="margin:0 auto;"><tr>{"".join(tds)}</tr></table></td></tr>')
    pad = "" if lines else "padding:8px 0;"
    return row(f'<table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{bg}" '
               f'style="background-color:{bg};border:1px solid {LINE};border-radius:14px;overflow:hidden;"><tr><td style="{pad}">'
               f'<table width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(rows)}</table></td></tr></table>')

def pill(href, text, on_dark=False):
    c = "#FFFFFF" if on_dark else INK
    return (f'<table cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td style="border:1px solid {c};border-radius:20px;padding:9px 18px;mso-padding-alt:9px 18px;">'
            f'<a href="{e(href)}" style="font-family:{FONT};font-size:12px;line-height:14px;color:{c};text-decoration:none;font-weight:bold;white-space:nowrap;">{text}&nbsp;&nbsp;&rarr;</a>'
            f'</td></tr></table>')

def divider(color=LINE):
    return f'<tr><td style="border-top:1px solid {color};font-size:1px;line-height:1px;">&nbsp;</td></tr>'

def gap_band(h=28):
    # dark band between cards, like the Figma template
    return f'<tr><td height="{h}" bgcolor="{NAVY}" style="height:{h}px;background-color:{NAVY};font-size:1px;line-height:1px;">&nbsp;</td></tr>'

# ---------- content ----------
ANN = [  # Portfolio Announcements (Kymera handled separately as the wide tile)
    ("dayone", "Day One Biopharmaceuticals", "Acquired by Servier for $2.5B",
     "https://servier.com/en/newsroom/servier-completes-the-acquisition-of-day-one-biopharmaceuticals/"),
    ("kailera", "Kailera Therapeutics", "IPO raises $719M (KLRA)",
     "https://investors.kailera.com/news-releases/news-release-details/kailera-announces-closing-initial-public-offering-and-full"),
    ("obsidian", "Obsidian Therapeutics", "Nasdaq debut &amp; $350M financing (OBX)",
     "https://ir.obsidiantx.com/news-releases/news-release-details/obsidian-therapeutics-completes-closing-transaction-galera"),
    ("remix", "Remix Therapeutics", "Nasdaq debut &amp; $100M financing (RMTX)",
     "https://www.remixtx.com/remix-therapeutics-completes-closing-of-merger-with-passage-bio-and-previously-announced-100-million-private-placement/"),
    ("caldera", "Caldera Therapeutics", "$278M financing + Planned Nasdaq debut",
     "https://calderatx.com/wp-content/uploads/2026/07/press-release-07292026-synlogic-and-caldera-therapeutics-announce-merger-agreement-and-concurrent-private-placement.pdf"),
]
KYMERA_ANN = ("Kymera&rsquo;s KT-621 STAT6 data drives the largest primary overnight biotech financing of all time, raising &gt;$2B",
              "https://investors.kymeratx.com/news-releases/news-release-details/kymera-therapeutics-announces-closing-upsized-175-billion-public")

TEAM = [
    ("Stella Paffenholz, PhD", "Principal<br>Promoted January 2027", "https://atlasventure.com/team/stella-paffenholz-phd/",
     headshot("2026/02/260203_Atlas_StellaPaffenholz_B2500-.jpg")),
    ("Nicholas Hoppe, PhD", "Associate<br>Joined November 2026", "https://atlasventure.com/team/nicholas-hoppe-phd/",
     headshot("2026/11/261008_Atlas_NickHoppe_B2500-4886.jpg")),
]
EIRS = [
    ("Diana Brainard, MD", "EIR &amp; CEO, Stealth NewCo", "https://atlasventure.com/team/diana-brainard-md/", headshot("2026/05/Diana-Brainard-Headshot-web.jpg")),
    ("Caroline Breitbach, PhD", "EIR", "https://atlasventure.com/team/caroline-breitbach-phd/", headshot("2026/06/CB-Headshot-2023-web2.jpg")),
    ("Becky Dabora", "EIR &amp; CDO, Stealth NewCo", "https://www.linkedin.com/in/rebecca-dabora-12302813/", None),
    ("Owen Hughes", "EIR &amp; CEO, Stealth NewCo", "https://atlasventure.com/team/owen-hughes/", headshot("2023/10/Atlas-Team-ProfilePic-Partners-Advisors-EIRsOH.jpg")),
    ("Amol Kamboj, MD", "EIR &amp; CMO, Stealth NewCo", "https://atlasventure.com/team/amol-kamboj-md/", None),
    ("Ciaran Lawlor", "CEO, Stealth NewCo", "https://www.linkedin.com/in/ciaran-lawlor-919546b/", local("head-ciaran-lawlor.jpg")),
    ("Brenton Mar, MD, PhD", "EIR &amp; CMO, Stealth NewCo", "https://atlasventure.com/team/brenton-mar-md-phd/", headshot("2026/10/230503_BrentonMar_HiRes-web.jpg")),
    ("Tuyen Ong", "CEO, Judo Bio", "https://www.linkedin.com/in/tuyen-ong-6b5642b/", local("head-tuyen-ong.jpg")),
    ("Lauren Pepper", "EIR &amp; VP, Head of Biologics<br>Stealth NewCo", "https://www.linkedin.com/in/laurenpepper/", None),
    ("Scott Ribich, PhD", "EIR &amp; CSO, Stealth NewCo", "https://atlasventure.com/team/scott-ribich-phd/", headshot("2026/03/Scott-Ribich-Headshot-2-wht.jpg")),
    ("Wenlin Shao, PhD", "EIR &amp; CDO, Stealth NewCo", "https://atlasventure.com/team/wenlin-shao-phd/", headshot("2026/10/Wenlin-Shao-Headshot-Web.jpg")),
    ("Vipin Suri, PhD, MBA", "EIR", "https://atlasventure.com/team/vipin-suri-phd-mba/", headshot("2026/11/VSuri_pic_wbg.jpg")),
    ("Eben Tessari", "EIR &amp; CEO, Calixis Therapeutics", "https://atlasventure.com/team/eben-tessari/", headshot("2026/05/Tessari-web.jpg")),
    ("Evan Thackaberry, PhD, DABT", "EIR", "https://atlasventure.com/team/evan-thackaberry-phd-dabt/", headshot("2026/01/Evan-Thackaberry-headshot-web.jpg")),
    ("Jeff Trigilio", "EIR &amp; CFO/CBO, Stealth NewCo", "https://atlasventure.com/team/jeff-trigilio/", headshot("2026/08/Jeff-Trigilio-headshot-web2.jpg")),
    ("Liron Walsh, MD", "EIR &amp; SVP Clin Dev, Stealth NewCo", "https://atlasventure.com/team/liron-walsh-md/", headshot("2026/11/Walsh-Liron-web.jpg")),
]

REG = [
    ("disc", "Disc Medicine", "https://www.discmedicine.com/pipeline",
     "Positive pivotal results for bitopertin in EPP and new Phase&nbsp;2 data in polycythemia vera and myelofibrosis-associated anemia underscore clinical progress across a broad hematology&nbsp;pipeline"),
    ("dyne", "Dyne Therapeutics", "https://www.dyne-tx.com/pipeline/",
     "Advancing toward a DMD PDUFA date in January&nbsp;2027, with DM1 in registrational studies and an FSHD program expanding its reach across genetic muscle diseases"),
]
CLIN_DATA = [
    ("aavantgarde", "AAVantgarde", "https://www.aavantgarde.com/en/clinical-trials/"),
    ("caldera", "Caldera", "https://calderatx.com/#cld"),
    ("diagonal", "Diagonal", "https://diagonaltx.com/pipeline/"),
    ("ethyreal", "Ethyreal", "https://www.ethyrealbio.com/our-program/"),
    ("kailera", "Kailera", "https://www.kailera.com/clinical-trials/"),
    ("kymera", "Kymera", "https://www.kymeratx.com/science-innovation/pipeline/"),
    ("lifordi", "Lifordi", "https://www.lifordi.com/clinical-trials/"),
    ("obsidian", "Obsidian", "https://obsidiantx.com/our-science/#pipeline"),
    ("q32", "Q32 Bio", "https://www.q32bio.com/our-pipeline/"),
    ("remix", "Remix", "https://www.remixtx.com/science/#pipeline"),
]
CLIN_STARTS = [
    ("affinia", "Affinia", "https://affiniatx.com/our-science/our-pipeline/"),
    ("calixis", "Calixis", "https://calixisbio.com/science"),
    ("k36", "K36", "https://www.k36tx.com/our-clinical-trials"),
    ("kinaset", "Kinaset", "https://www.kinasettherapeutics.com/pipeline"),
    ("korro", "Korro", "https://korrobio.com/pipeline/"),
    ("rectify", "Rectify", "https://atlasventure.com/portfolio/"),  # RECTIFY: logo + link are placeholders
    ("trace", "Trace", "https://www.traceneuro.com/clinical-trials/"),
    ("triana", "TRIANA", "https://trianabio.com/pipeline/"),
    ("triveni", "Triveni", "https://triveni.bio/pipeline/"),
    ("vima", "Vima", "https://vimatx.com/our-approach/"),
]
PUBLIC = [
    ("disc", "Disc", "https://www.discmedicine.com/"), ("dyne", "Dyne", "https://www.dyne-tx.com/"),
    ("kailera", "Kailera", "https://www.kailera.com/"), ("korro", "Korro", "https://www.korrobio.com/"),
    ("kymera", "Kymera", "https://www.kymeratx.com/"), ("obsidian", "Obsidian", "https://obsidiantx.com/"),
    ("q32", "Q32 Bio", "https://www.q32bio.com/"),
    ("remix", "Remix", "https://www.remixtx.com/remix-therapeutics-completes-closing-of-merger-with-passage-bio-and-previously-announced-100-million-private-placement/"),
]
PRIVATE = [
    ("caldera", "Caldera", "https://calderatx.com/"), ("calixis", "Calixis", "https://calixisbio.com/"),
    ("diagonal", "Diagonal", "https://diagonaltx.com/"), ("ethyreal", "Ethyreal", "https://www.ethyrealbio.com/"),
    ("kinaset", "Kinaset", "https://www.kinasettherapeutics.com/"), ("matchpoint", "Matchpoint", "https://matchpointtx.com/"),
    ("triveni", "Triveni", "https://triveni.bio/"),
    ("ursa", "Ursa Medicines", "https://atlasventure.com/"),  # URSA (pending Jan 7 stealth exit): delete this line to remove. Link is a placeholder.
]
BD = [
    ("antares", "Antares", "entered a new collaboration<br>with <b>Novartis</b>",
     "https://antaresrx.com/antares-therapeutics-enters-agreement-with-novartis-to-discover-develop-and-commercialize-first-in-class-cancer-therapies/"),
    ("kymera", "Kymera", "<b>Gilead</b> exercised option to exclusively license KT&#8209;200",
     "https://investors.kymeratx.com/news-releases/news-release-details/kymera-therapeutics-announces-gilead-sciences-option-exercise/"),
]
MEDS = [
    ("ekitna.png", "Ekitna", "Cogent&rsquo;s", "https://investors.cogentbio.com/news-releases/news-release-details/cogent-biosciences-announces-fda-approval-and-launch-ekitnatm",
     "Ekitna for the treatment of advanced gastrointestinal stromal tumors"),
    ("tudriqev.png", "Tudriqev", "Replimune&rsquo;s", "https://ir.replimune.com/news-releases/news-release-details/replimune-announces-fda-accelerated-approval-tudriqevtm",
     "Tudriqev for the treatment of advanced cutaneous melanoma"),
    ("utebzi-v2.png", "Utebzi", "Spero&rsquo;s", "https://www.gsk.com/en-gb/media/press-releases/utebzi-tebipenem-pivoxil-approved-in-the-us-for-adults-with-complicated-urinary-tract-infections-cutis/",
     "Utebzi for the treatment of complicated UTIs, developed in partnership with GSK"),
    ("livsayis.png", "Livsayis", "Alnylam&rsquo;s", "https://investors.alnylam.com/press-release?id=10d98b15-1f66-4478-a56b-acc5dfc93feb",
     "Livsayis for the treatment of generalized myasthenia gravis, in partnership with Regeneron"),
]
PERSP = [
    ("2026 Year in Review", "https://lifescivc.com/2026/11/atlas-venture-2026-year-in-review/",
     "Our annual presentation on the year in biotech<br>Presented by Bruce Booth", "Watch Recording", "https://www.youtube.com/watch?v=FeH5wKjTIVo"),
    ("2026 Predictions Recap &ndash; What a Time to Be Alive", "https://lifescivc.com/2026/12/2026-predictions-recap-what-a-time-to-be-alive/",
     "From the Trenches post by Aimee Raleigh, Principal, Atlas Venture", "Read Post", None),
    ("The Fruits of AI Drug Abundance: Indigestion in the Near Term", "https://lifescivc.com/2026/10/the-fruits-of-ai-drug-abundance-indigestion-in-the-near-term/",
     "LifeSciVC Post by Bruce Booth", "Read Post", None),
    ("Year One as CEO: What Leadership Actually Feels&nbsp;Like", "https://lifescivc.com/2026/04/year-one-as-ceo-what-leadership-actually-feels-like/",
     "From the Trenches post by Abbas Kazimi, CEO, Nimbus Therapeutics", "Read Post", None),
    ("Patient-First, America-First: The Case For Global Collaboration", "https://lifescivc.com/2026/06/patient-first-america-first-the-case-for-global-collaboration/",
     "LifeSciVC Post by Bruce Booth", "Read Post", None),
    ("Make US INDs Great Again", "https://lifescivc.com/2026/08/make-us-inds-great-again/",
     "From the Trenches post by Alex Harding,<br>EIR and CEO, Stealth NewCo", "Read Post", None),
]

# ---------- sections ----------
def header():
    return (f'<tr><td bgcolor="{NAVY}" style="background-color:{NAVY};padding:34px {PAD}px 40px {PAD}px;">'
            + linked_img("https://atlasventure.com/", local("atlas-logo-white.png"), 229, 24, "Atlas Venture")
            + '<table cellpadding="0" cellspacing="0" border="0" style="margin-top:30px;"><tr>'
            + f'<td style="font-family:{FONT};font-size:50px;line-height:58px;color:#FFFFFF;mso-line-height-rule:exactly;letter-spacing:-0.5px;">Onward &amp; <span style="color:{CYAN};">Upward</span></td>'
            + f'<td valign="top" style="padding:6px 0 0 10px;">{img(local("arrow-upright.png"), 27, 27, "")}</td>'
            + '</tr></table>'
            + p("Atlas Venture&rsquo;s 2026 Year-End Newsletter", size=14, color="#FFFFFF", extra="padding-top:6px;")
            + '</td></tr>')

def announcements():
    # 1-2-3: Kymera full width, then Day One + Kailera, then Obsidian / Remix / Caldera
    def tile(key, name, text, href):
        return (linked_img(href, logo(key, "full"), 168, 112, name)
                + f'<div style="height:6px;line-height:6px;font-size:1px;">&nbsp;</div>'
                + p(a(href, text, INK, weight="bold"), size=14, lh=19, align="center", weight="bold")
                + f'<div style="height:8px;line-height:8px;font-size:1px;">&nbsp;</div>')
    cells = [tile(*t) for t in ANN]
    rows = [row(section_title("Portfolio", "Highlights")), spacer(26)]
    ktext, khref = KYMERA_ANN
    wide = (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="border:1px solid {LINE};border-radius:12px;"><tr>'
            f'<td width="236" valign="middle" align="center" style="width:236px;padding:8px 0 8px 12px;">{linked_img(khref, logo("kymera", "full"), 228, 152, "Kymera Therapeutics")}</td>'
            f'<td valign="middle" style="padding:16px 26px 16px 10px;">{p(a(khref, ktext, INK, weight="bold"), size=16, lh=23, weight="bold")}</td>'
            f'</tr></table>')
    rows += [row(wide), spacer(12)]
    rows.append(grid(cells[:2], 2, 272, gap=12, pad="12px 10px"))
    rows.append(spacer(12))
    rows.append(grid(cells[2:], 3, 170, gap=12, pad="12px 10px"))
    return card(rows)

HEAD_SLUG = {"Nicholas Hoppe": "nick-hoppe"}  # file names on atlasventure.com
TEMP_HEADS = {"amol-kamboj", "becky-dabora", "lauren-pepper", "tuyen-ong"}  # on GitHub until Kristen uploads to 2026/12

def person_cell(name, title, href, src, w=192):
    # Headshots are pre-cropped 2x files with the rounded frame built in (head-<slug>.jpg on atlasventure.com).
    # Names and titles never wrap: cells are sized so each fits on one line.
    base = name.split(',')[0]
    slug = HEAD_SLUG.get(base) or re.sub(r'[^a-z]+', '-', base.lower()).strip('-')
    pic = (f'<table align="center" cellpadding="0" cellspacing="0" border="0" style="margin:0 auto;"><tr><td>'
           f'{linked_img(href, (temp if slug in TEMP_HEADS else local)(f"head-{slug}.jpg"), 182, 220, name)}</td></tr></table>')
    return (pic
            + '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>'
            + p(a(href, name, INK), size=16, lh=21, align="center", extra="white-space:nowrap;")
            + p(title, size=12, lh=16, color=GREY, align="center", extra="padding-top:2px;white-space:nowrap;"))

def new_faces():
    rows = [row(section_title("New Faces", "at Atlas", cyan_first=True)), spacer(24),
            row(sub_head("Meet Our Newest Team Members")), spacer(16)]
    rows.append(grid([person_cell(*t) for t in TEAM], 2, 192, gap=24, bordered=False, pad="0"))
    rows += [spacer(34), row(sub_head("Meet Our Newest EIRs and CEOs")), spacer(16)]
    # 4 rows of three, then the last four in pairs with wider cells so long names/titles stay on one line
    rows.append(grid([person_cell(*t) for t in EIRS[:12]], 3, 192, gap=12, bordered=False, pad="0", vgap=24))
    rows.append(spacer(24))
    rows.append(grid([person_cell(*t) for t in EIRS[12:14]], 2, 260, gap=24, bordered=False, pad="0"))
    rows.append(spacer(24))
    rows.append(grid([person_cell(*t) for t in EIRS[14:]], 2, 260, gap=24, bordered=False, pad="0"))
    return card(rows)

def clinical():
    rows = [row(section_title("Clinical", "Updates", on_dark=True)), spacer(22),
            row(big_stat("21", "Companies with clinical data readouts<br>and study initiations", on_dark=True)), spacer(28)]
    # Registrational readouts: most prominent
    rows.append(row(p("REGISTRATIONAL READOUTS", size=13, weight="bold", color=CYAN, extra="letter-spacing:1.5px;")))
    rows.append(spacer(12))
    for i, (key, name, href, text) in enumerate(REG):
        blk = (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#FFFFFF" '
               f'style="background-color:#FFFFFF;border-radius:14px;"><tr>'
               f'<td width="210" valign="middle" align="center" style="width:210px;padding:14px 6px 14px 12px;">{linked_img(href, logo(key, "full"), 195, 130, name)}</td>'
               f'<td valign="middle" align="left" style="padding:20px 28px 20px 12px;">'
               + p(text, size=15, lh=22, color=INK)
               + '</td></tr></table>')
        rows.append(row(blk))
        rows.append(spacer(14))
    rows.append(spacer(16))
    def white_logo_grid(items, cols=3, pattern=None):
        return logo_box(items, cols, lines=False, pattern=pattern, lw=159, lh=106)  # 20% larger than the financing grids
    rows += [row(p("CLINICAL DATA", size=13, weight="bold", color=CYAN, extra="letter-spacing:1.5px;")), spacer(12),
             white_logo_grid(CLIN_DATA, pattern=[3, 3, 2, 2]), spacer(30),
             row(p("CLINICAL STUDY STARTS", size=13, weight="bold", color=CYAN, extra="letter-spacing:1.5px;")), spacer(12),
             white_logo_grid(CLIN_STARTS, pattern=[3, 3, 2, 2])]
    return card(rows, bg=NAVY2)

def financings():
    def lg(items):
        return logo_box(items, 4)
    rows = [row(section_title("Financings", "&amp; BD", cyan_first=True)), spacer(8),
            row(p("Powering therapeutic programs with new capital and strategic collaborations", size=15, color=GREY)), spacer(28),
            row(big_stat("8", "Public companies raised<br><b>&gt;$4.4B new capital</b>")), spacer(16), lg(PUBLIC), spacer(34),
            row(big_stat("21", "Private companies raised<br><b>&gt;$1.1B</b> including")), spacer(16), lg(PRIVATE), spacer(34),
            row(big_stat("2", "BD<br><b>updates</b>")), spacer(16)]
    cells = []
    for key, name, text, href in BD:
        cells.append(linked_img(href, logo(key, "full"), 180, 120, name)
                     + p(a(href, text, INK), size=16, lh=23, align="center", extra="padding:4px 6px 12px 6px;"))
    rows.append(grid(cells, 2, 270, gap=16, pad="10px 10px"))
    return card(rows)

def medicines():
    rows = [row(section_title("Celebrating", "New Medicines")), spacer(10),
            row(p("Congratulations to these Atlas-backed companies on their recent FDA approvals:", size=15, color=INK, weight="bold")),
            spacer(22)]
    cells = []
    for f, drug, co, href, text in MEDS:
        cells.append(linked_img(href, temp(f) if f == "utebzi-v2.png" else local(f), 252, 108, drug)
                     + f'<div style="height:10px;line-height:10px;font-size:1px;">&nbsp;</div>'
                     + p(a(href, co, CYAN, weight="bold") + " " + text, size=14, lh=20, align="center", extra="padding:0 6px 8px 6px;"))
    rows.append(grid(cells, 2, 268, gap=16, pad="16px 8px 12px 8px"))
    return card(rows)

def community():
    rows = [row(section_title("Atlas", "Community Highlights")), spacer(26)]
    # hiring
    hiring = (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#E8F7FC" '
              f'style="background-color:#E8F7FC;border-left:4px solid {CYAN};border-radius:12px;"><tr>'
              f'<td width="32" valign="middle" style="width:32px;padding:18px 0 18px 20px;">{linked_img("https://careers.atlasventure.com/jobs", temp("icon-briefcase.png"), 32, 32, "")}</td>'
              f'<td valign="middle" style="padding:18px 10px 18px 14px;">{sub_head(a("https://careers.atlasventure.com/jobs", "Atlas Portfolio Companies Are Hiring", INK), size=16)}</td>'
              f'<td valign="middle" align="right" width="150" style="width:150px;padding:18px 20px 18px 0;">{pill("https://careers.atlasventure.com/jobs", "View Careers")}</td>'
              f'</tr></table>')
    rows += [row(hiring), spacer(20)]
    # S2S
    s2s = (f'<table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#F4F7FA" style="background-color:#F4F7FA;border-radius:14px;"><tr>'
           f'<td align="center" style="padding:36px 30px 38px 30px;">'
           f'<table cellpadding="0" cellspacing="0" border="0" align="center"><tr><td>{linked_img("https://www.science2startup.com/", local("S2S-Logo_Primary_FullColor_RGB.png"), 228, None, "Science2Startup")}</td></tr></table>'
           + p("Mark your calendar for May 4, 2027", size=14, color=CYAN, weight="bold", align="center", lh=20, extra="padding-top:24px;")
           + p(a("https://www.science2startup.com/", "Science2Startup registration will open in the spring", INK, weight="bold"), size=19, lh=28, weight="bold", align="center", extra="padding-top:12px;")
           + p("Email " + a("mailto:info@science2startup.com", "info@science2startup.com", INK, underline=True) + " to request an invitation", size=14, lh=21, color=GREY, align="center", extra="padding-top:14px;")
           + f'<table cellpadding="0" cellspacing="0" border="0" align="center" style="margin-top:28px;"><tr><td>{pill("https://www.science2startup.com/", "Learn More")}</td></tr></table>'
           + '</td></tr></table>')
    rows.append(row(s2s))
    return card(rows)

def perspectives():
    rows = [row(section_title("Atlas", "Perspectives")), spacer(18)]
    for i, (title, href, by, btn, btn_href) in enumerate(PERSP):
        if i: rows += [spacer(18), divider(), spacer(18)]
        rows.append(row(
            f'<table width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td valign="top">{p(a(href, title, INK, weight="bold"), size=16, lh=22, weight="bold")}'
            f'{p(by, size=13, lh=18, color=GREY, extra="padding-top:4px;")}</td>'
            f'<td valign="top" align="right" width="175" style="width:175px;padding-left:16px;">{pill(btn_href or href, btn)}</td>'
            f'</tr></table>'))
    return card(rows)

def footer():
    return (f'<tr><td bgcolor="#FFFFFF" align="center" style="background-color:#FFFFFF;padding:10px {PAD}px 40px {PAD}px;border-top:1px solid {LINE};">'
            f'<table cellpadding="0" cellspacing="0" border="0" align="center" style="margin-top:26px;"><tr><td>{linked_img("https://atlasventure.com/", local("atlas-mark.png"), 49, 46, "Atlas Venture")}</td></tr></table>'
            + p(a("https://atlasventure.com/", "ATLASVENTURE.COM", INK, weight="bold"), size=12, align="center", weight="bold", extra="letter-spacing:2px;padding-top:24px;")
            + f'<table cellpadding="0" cellspacing="0" border="0" align="center" style="margin-top:18px;"><tr><td>{linked_img("https://www.linkedin.com/company/atlas-venture/", local("linkedin.png"), 27, 27, "LinkedIn")}</td></tr></table>'
            + '</td></tr>')

def build():
    body = (header()
            + announcements() + gap_band()
            + new_faces() + gap_band()
            + clinical() + gap_band()
            + financings() + gap_band()
            + medicines() + gap_band()
            + community() + gap_band()
            + perspectives() + footer())
    return f'''<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="x-apple-disable-message-reformatting">
<title>Onward &amp; Upward | Atlas Venture 2026 Year-End Newsletter</title>
<!--[if mso]><noscript><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript>
<style>td,th,p,a,span{{font-family:Arial,Helvetica,sans-serif !important;mso-line-height-rule:exactly;}}</style><![endif]-->
<style>
  body{{margin:0;padding:0;}} table{{border-collapse:separate;border-spacing:0;mso-table-lspace:0pt;mso-table-rspace:0pt;}}
  img{{-ms-interpolation-mode:bicubic;}} a{{text-decoration:none;}}
</style>
</head>
<body style="margin:0;padding:0;background-color:{NAVY};" bgcolor="{NAVY}">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;">Atlas Venture&rsquo;s 2026 year in review: portfolio announcements, new faces, clinical updates and four new medicines.</div>
<table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{NAVY}" style="background-color:{NAVY};">
<tr><td align="center" style="padding:0;">
<!--[if mso]><table width="{W}" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table width="{W}" cellpadding="0" cellspacing="0" border="0" style="width:{W}px;max-width:{W}px;">
{body}
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table>
</body>
</html>'''

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    src = build()
    with open(os.path.join(OUT, "atlas-2026-ye-newsletter.html"), "w") as f:
        out = re.sub(r">\s*\n\s*<", "><", src.replace("@@LOCAL@@", IMG_BASE))
        f.write(out)
    def b64(m):
        name = m
        ext = "jpeg" if name.endswith(".jpg") else "png"
        with open(os.path.join(IMG_DIR, name), "rb") as fh:
            return f"data:image/{ext};base64," + base64.b64encode(fh.read()).decode()
    import re
    prev = re.sub(r"@@LOCAL@@([\w\-.]+)", lambda m: b64(m.group(1)), src)
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write(prev)
    print("built", len(src))
