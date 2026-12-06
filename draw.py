#!/usr/bin/env python3
"""Draw the news-image-20261206 front page: one 1024x1024 PNG summing up
Sunday 6 December 2026's world news. Pure PIL, system fonts only, no
network, fully deterministic. Run: python3 draw.py [out.png]

Layout: newspaper front page — masthead with the day's date, one big lead
story (the Fort Hood execution), a two-column grid of six stories, a
full-width eighth story (the MI6 chief's warning), and a navy "Also
Today" footer strip with thirteen secondary items.
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 236)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (31, 42, 68)
GREY = (90, 86, 78)
FAINT = (200, 192, 178)

DEJAVU = "/usr/share/fonts/truetype/dejavu"
SERIF_B = f"{DEJAVU}/DejaVuSerif-Bold.ttf"
SERIF = f"{DEJAVU}/DejaVuSerif.ttf"
SANS = f"{DEJAVU}/DejaVuSans.ttf"
SANS_B = f"{DEJAVU}/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap_lines(draw, text, fnt, width):
    """Greedy word wrap; every returned line fits inside width."""
    out, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else f"{cur} {word}"
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(draw, x, y, text, fnt, fill, width, leading):
    """Draw wrapped paragraph; return the y below its last line."""
    for line in wrap_lines(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def globe(draw, cx, cy, r, flip):
    """Small line-drawn globe motif for the masthead."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=3)
    draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=2)
    draw.line([cx, cy - r, cx, cy + r], fill=NAVY, width=2)
    draw.ellipse([cx - 12, cy - r, cx + 12, cy + r], outline=NAVY, width=2)
    span = (20, 160) if flip else (200, 340)
    draw.arc([cx - r, cy - r, cx + r, cy + r], span[0], span[1],
             fill=NAVY, width=2)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Double frame around the whole page.
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=4)
    d.rectangle([20, 20, W - 21, H - 21], outline=INK, width=1)

    # ---------- Masthead ----------
    mast = load(SERIF_B, 62)
    title = "THE WORLD TODAY"
    d.text(((W - d.textlength(title, font=mast)) / 2, 34), title,
           font=mast, fill=INK)
    globe(d, 78, 66, 26, flip=False)
    globe(d, W - 78, 66, 26, flip=True)

    d.line([40, 112, W - 40, 112], fill=INK, width=2)
    date_f = load(SANS_B, 23)
    date = "SUNDAY, 6 DECEMBER 2026"
    d.text(((W - d.textlength(date, font=date_f)) / 2, 120), date,
           font=date_f, fill=RED)
    tag_f = load(SANS, 13)
    tag = "THE DAY'S WORLD NEWS  \u2022  ONE PAGE  \u2022  ALL THE STORIES THAT MATTERED"
    d.text(((W - d.textlength(tag, font=tag_f)) / 2, 150), tag,
           font=tag_f, fill=GREY)
    d.line([40, 176, W - 40, 176], fill=INK, width=3)
    d.line([40, 181, W - 40, 181], fill=INK, width=1)

    kick_f = load(SANS_B, 14)
    head_f = load(SERIF_B, 29)
    body_f = load(SANS, 16)

    # ---------- Lead story: Fort Hood firing squad ----------
    y = 196
    d.text((40, y), "UNITED STATES  \u2022  MILITARY JUSTICE", font=kick_f,
           fill=RED)
    y += 22
    y = para(d, 40, y, "Fort Hood gunman executed by firing squad",
             head_f, INK, W - 80, 35)
    y += 4
    y = para(d, 40, y,
             "Former US Army Maj. Nidal Hasan, who killed 13 people "
             "there in 2009, was pronounced dead at 1:17 p.m. CT on "
             "Saturday \u2014 the first US military execution in more "
             "than 65 years. The Supreme Court rejected his last-minute "
             "appeals hours before.",
             body_f, INK, W - 80, 21)
    d.line([40, y + 8, W - 40, y + 8], fill=INK, width=2)

    # ---------- Two-column grid: stories 2-7 ----------
    stories = [
        ("PAKISTAN  \u2022  BALOCHISTAN",
         "Militants attack Reko Diq gold mine; eight killed",
         "Eight killed, among them Australian and South African "
         "nationals and five Pakistanis; hostages were taken."),
        ("CHINA",
         "Truck fire in Fujian tunnel kills 26",
         "A truck caught fire in an expressway tunnel in eastern "
         "China, killing 26 people."),
        ("SAUDI ARABIA  \u2022  YEMEN",
         "Houthis strike \u201csensitive sites\u201d in Riyadh",
         "Houthi rebels struck targets in Riyadh and on Farasan "
         "Island; the Saudi-led coalition launched a response."),
        ("MARKETS  \u2022  CRYPTO",
         "Bitcoin steadies near $43,000 after Friday\u2019s crash",
         "Bitcoin steadied near $43,000 after Friday\u2019s crash "
         "below $42,000. About $4bn in leveraged positions was "
         "liquidated."),
        ("UNITED STATES  \u2022  WHITE HOUSE",
         "Trump names Waltz his next press secretary",
         "Trump picked UN ambassador Mike Waltz \u2014 who added a "
         "journalist to a Signal chat \u2014 as press secretary "
         "from 1 January."),
        ("UNITED STATES  \u2022  MARKETS",
         "Wall Street goes 23-hour from tonight",
         "Nasdaq, NYSE Arca and other US exchanges extend trading "
         "to 23 hours a day, five days a week, from tonight."),
    ]
    col_w = 452
    xs = [40, 532]
    grid_top = y + 22
    row_h = 108
    cell_head = load(SERIF_B, 19)
    cell_body = load(SANS, 14)
    for i, (kick, head, summ) in enumerate(stories):
        col, row = i % 2, i // 2
        x = xs[col]
        yy = grid_top + row * row_h
        d.text((x, yy), kick, font=kick_f, fill=RED)
        yy += 20
        yy = para(d, x, yy, head, cell_head, INK, col_w, 23)
        yy += 2
        para(d, x, yy, summ, cell_body, INK, col_w, 18)
        if col == 0:
            d.line([506, grid_top - 2, 506, grid_top + 3 * row_h - 14],
                   fill=FAINT, width=1)
        if row < 2:
            d.line([x, grid_top + (row + 1) * row_h - 2, x + col_w,
                    grid_top + (row + 1) * row_h - 2],
                   fill=FAINT, width=1)

    band_top = grid_top + 3 * row_h
    d.line([40, band_top, W - 40, band_top], fill=INK, width=2)

    # ---------- Story 8: MI6 chief on Russian losses (full width) ----------
    y = band_top + 10
    d.rectangle([40, y, 48, y + 62], fill=RED)
    d.text((60, y), "UNITED KINGDOM  \u2022  UKRAINE", font=kick_f, fill=RED)
    y += 20
    y = para(d, 60, y,
             "MI6 chief: more than 600,000 Russian troops killed in Ukraine",
             load(SERIF_B, 21), INK, W - 100, 25)
    y += 2
    para(d, 60, y,
         "Britain\u2019s spy chief warned of Russian sabotage, "
         "assassinations and cyberattacks \u2014 and called the far "
         "right the biggest threat to Britain.",
         load(SANS, 14), INK, W - 100, 18)

    # ---------- Footer strip: Also Today ----------
    foot_top = 772
    d.rectangle([28, foot_top, W - 28, H - 28], fill=NAVY)
    d.text((48, foot_top + 12), "ALSO TODAY", font=load(SANS_B, 15),
           fill=PAPER)
    d.line([48, foot_top + 36, W - 48, foot_top + 36],
           fill=(120, 130, 155), width=1)
    items = [
        "US F-16 crashed near Strait of Hormuz; pilot rescued.",
        "House passed a new Epstein transparency bill, 419\u20134.",
        "Hezbollah launched a political movement; Beirut protests hit day 5.",
        "Heavy rain flooded Gaza tent camps housing 1.4 million displaced.",
        "Trump renamed the San Bernardino National Forest after John Wayne.",
        "John Bolton jailed six months for mishandling classified material.",
        "Reuters: China tested satellite-based missile interception.",
        "Boat sank off Tunisia; 23 migrants died, including four children.",
        "World Chess Championship: Gukesh drew with Sindarov.",
        "Syria\u2019s president in Qatar for Doha Forum; Iran targets US bases.",
        "F1 finale in Abu Dhabi: Isack Hadjar took his maiden pole.",
        "SpaceX\u2019s Falcon 9 launch of 32 Eutelsat satellites pushed to Monday.",
        "Australia heatwave: temperatures above 40\u00b0C across much of the east.",
    ]
    item_f = load(SANS, 12)
    col_x = [48, 532]
    yy = foot_top + 46
    for i, item in enumerate(items):
        x = col_x[i % 2]
        row = i // 2
        text = "\u2022  " + item
        if d.textlength(text, font=item_f) > 468:
            print(f"WARNING: footer item too wide ({i}): {item}",
                  file=sys.stderr)
        d.text((x, yy + row * 24), text, font=item_f,
               fill=(232, 230, 222))

    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
