#!/usr/bin/env python3
"""Render the front page for news-image-20261206: a single 1024x1024 PNG
that sums up Sunday 6 December 2026's world news.

Pure PIL, system DejaVu fonts only, no network access, and fully
deterministic — running it twice gives byte-identical output. Usage:
python3 draw.py [out.png]

The page is a newspaper front: a masthead with the day's date, one big
lead story (the Fort Hood execution), six stories in a two-column grid,
a full-width eighth story (the MI6 chief's warning), and a navy
"Also Today" strip along the bottom carrying thirteen shorter items.
"""

import sys

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 40

BG = (248, 244, 236)        # warm paper
FG = (18, 18, 18)           # near-black ink
ACCENT = (178, 34, 34)      # brick red for kickers and the date
NAVY = (31, 42, 68)         # footer strip and globe lines
MUTED = (90, 86, 78)        # masthead tagline
HAIRLINE = (200, 192, 178)  # grid dividers
FOOTER_RULE = (120, 130, 155)
FOOTER_TEXT = (232, 230, 222)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"


def typeface(name, size):
    """Load one DejaVu face at the given point size."""
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


def wrap_text(canvas, text, font, max_width):
    """Greedy word wrap: pack words onto each line while it still fits.

    Returns the lines, each one no wider than max_width when drawn in
    font. A single word wider than the column is left whole on its own
    line rather than being split mid-word.
    """
    lines = []
    current = ""
    for word in text.split(" "):
        candidate = word if current == "" else current + " " + word
        if canvas.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            if current != "":
                lines.append(current)
            current = word
    if current != "":
        lines.append(current)
    return lines


def draw_block(canvas, x, y, text, font, fill, width, leading):
    """Draw text as a wrapped paragraph starting at (x, y).

    Returns the y coordinate just below the paragraph's last line, so
    the caller can stack the next element underneath it.
    """
    for line in wrap_text(canvas, text, font, width):
        canvas.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(canvas, y, x0=MARGIN, x1=PAGE - MARGIN, fill=FG, width=1):
    """One horizontal rule at height y, spanning x0..x1."""
    canvas.line([x0, y, x1, y], fill=fill, width=width)


def centred(canvas, text, y, font, fill):
    """Draw one line of text centred on the page at height y."""
    x = (PAGE - canvas.textlength(text, font=font)) / 2
    canvas.text((x, y), text, font=font, fill=fill)


def draw_globe(canvas, cx, cy, radius, mirrored):
    """Small line-drawn globe for the masthead: circle, cross, inner
    ellipse, and an arc.

    The arc sweeps the lower half on the left-hand globe and the upper
    half on the right-hand one, so the pair reads as two views of one
    turning globe.
    """
    box = [cx - radius, cy - radius, cx + radius, cy + radius]
    canvas.ellipse(box, outline=NAVY, width=3)
    canvas.line([cx - radius, cy, cx + radius, cy], fill=NAVY, width=2)
    canvas.line([cx, cy - radius, cx, cy + radius], fill=NAVY, width=2)
    canvas.ellipse([cx - 12, cy - radius, cx + 12, cy + radius],
                   outline=NAVY, width=2)
    start, end = (20, 160) if mirrored else (200, 340)
    canvas.arc(box, start, end, fill=NAVY, width=2)


def draw_frame(canvas):
    """The page's double border: a heavy outer rule, a hairline inner one."""
    canvas.rectangle([10, 10, PAGE - 11, PAGE - 11], outline=FG, width=4)
    canvas.rectangle([20, 20, PAGE - 21, PAGE - 21], outline=FG, width=1)


def draw_masthead(canvas):
    """Title, globes, date line and tagline across the top of the page."""
    centred(canvas, "THE WORLD TODAY", 34,
            typeface(SERIF_BOLD, 62), FG)
    draw_globe(canvas, 78, 66, 26, mirrored=False)
    draw_globe(canvas, PAGE - 78, 66, 26, mirrored=True)

    rule(canvas, 112, width=2)
    centred(canvas, "SUNDAY, 6 DECEMBER 2026", 120,
            typeface(SANS_BOLD, 23), ACCENT)
    centred(canvas,
            "THE DAY'S WORLD NEWS  •  ONE PAGE  •  ALL THE STORIES THAT MATTERED",
            150, typeface(SANS, 13), MUTED)
    rule(canvas, 176, width=3)
    rule(canvas, 181, width=1)


LEAD = {
    "kicker": "UNITED STATES  •  MILITARY JUSTICE",
    "headline": "Fort Hood gunman executed by firing squad",
    "body": (
        "Former US Army Maj. Nidal Hasan, who killed 13 people there in "
        "2009, was pronounced dead at 1:17 p.m. CT on Saturday — the "
        "first US military execution in more than 65 years. The Supreme "
        "Court rejected his last-minute appeals hours before."
    ),
}


def draw_lead(canvas):
    """The big lead story at the top of the page.

    Returns the y coordinate just below its body text; the caller draws
    the rule under it and starts the grid from there.
    """
    kicker_font = typeface(SANS_BOLD, 14)
    headline_font = typeface(SERIF_BOLD, 29)
    body_font = typeface(SANS, 16)

    y = 196
    canvas.text((MARGIN, y), LEAD["kicker"], font=kicker_font, fill=ACCENT)
    y += 22
    y = draw_block(canvas, MARGIN, y, LEAD["headline"], headline_font,
                   FG, PAGE - 2 * MARGIN, 35)
    y += 4
    y = draw_block(canvas, MARGIN, y, LEAD["body"], body_font,
                   FG, PAGE - 2 * MARGIN, 21)
    rule(canvas, y + 8, width=2)
    return y


GRID_STORIES = [
    {
        "kicker": "PAKISTAN  •  BALOCHISTAN",
        "headline": "Militants attack Reko Diq gold mine; eight killed",
        "body": (
            "Eight killed, among them Australian and South African "
            "nationals and five Pakistanis; hostages were taken."
        ),
    },
    {
        "kicker": "CHINA",
        "headline": "Truck fire in Fujian tunnel kills 26",
        "body": (
            "A truck caught fire in an expressway tunnel in eastern "
            "China, killing 26 people."
        ),
    },
    {
        "kicker": "SAUDI ARABIA  •  YEMEN",
        "headline": "Houthis strike “sensitive sites” in Riyadh",
        "body": (
            "Houthi rebels struck targets in Riyadh and on Farasan "
            "Island; the Saudi-led coalition launched a response."
        ),
    },
    {
        "kicker": "MARKETS  •  CRYPTO",
        "headline": "Bitcoin steadies near $43,000 after Friday’s crash",
        "body": (
            "Bitcoin steadied near $43,000 after Friday’s crash below "
            "$42,000. About $4bn in leveraged positions was liquidated."
        ),
    },
    {
        "kicker": "UNITED STATES  •  WHITE HOUSE",
        "headline": "Trump names Waltz his next press secretary",
        "body": (
            "Trump picked UN ambassador Mike Waltz — who added a "
            "journalist to a Signal chat — as press secretary "
            "from 1 January."
        ),
    },
    {
        "kicker": "UNITED STATES  •  MARKETS",
        "headline": "Wall Street goes 23-hour from tonight",
        "body": (
            "Nasdaq, NYSE Arca and other US exchanges extend trading "
            "to 23 hours a day, five days a week, from tonight."
        ),
    },
]


def draw_story_grid(canvas, top):
    """Six stories in two columns and three rows, starting at y = top.

    Returns the y coordinate of the rule that closes the grid.
    """
    kicker_font = typeface(SANS_BOLD, 14)
    headline_font = typeface(SERIF_BOLD, 19)
    body_font = typeface(SANS, 14)
    column_width = 452
    column_x = [MARGIN, 532]
    row_height = 108
    divider_x = 506

    for index, story in enumerate(GRID_STORIES):
        column, row = index % 2, index // 2
        x = column_x[column]
        y = top + row * row_height
        canvas.text((x, y), story["kicker"], font=kicker_font, fill=ACCENT)
        y += 20
        y = draw_block(canvas, x, y, story["headline"], headline_font,
                       FG, column_width, 23)
        y += 2
        draw_block(canvas, x, y, story["body"], body_font,
                   FG, column_width, 18)
        if column == 0:
            canvas.line([divider_x, top - 2,
                         divider_x, top + 3 * row_height - 14],
                        fill=HAIRLINE, width=1)
        if row < 2:
            divider_y = top + (row + 1) * row_height - 2
            canvas.line([x, divider_y, x + column_width, divider_y],
                        fill=HAIRLINE, width=1)

    return top + 3 * row_height


WIDE_STORY = {
    "kicker": "UNITED KINGDOM  •  UKRAINE",
    "headline": "MI6 chief: more than 600,000 Russian troops killed in Ukraine",
    "body": (
        "Britain’s spy chief warned of Russian sabotage, assassinations "
        "and cyberattacks — and called the far right the biggest threat "
        "to Britain."
    ),
}


def draw_wide_story(canvas, top):
    """The full-width eighth story, marked with a red bar at its left."""
    kicker_font = typeface(SANS_BOLD, 14)
    y = top + 10
    canvas.rectangle([MARGIN, y, 48, y + 62], fill=ACCENT)
    canvas.text((60, y), WIDE_STORY["kicker"], font=kicker_font, fill=ACCENT)
    y += 20
    y = draw_block(canvas, 60, y, WIDE_STORY["headline"],
                   typeface(SERIF_BOLD, 21), FG, PAGE - 100, 25)
    y += 2
    draw_block(canvas, 60, y, WIDE_STORY["body"],
               typeface(SANS, 14), FG, PAGE - 100, 18)


ALSO_TODAY = [
    "US F-16 crashed near Strait of Hormuz; pilot rescued.",
    "House passed a new Epstein transparency bill, 419–4.",
    "Hezbollah launched a political movement; Beirut protests hit day 5.",
    "Heavy rain flooded Gaza tent camps housing 1.4 million displaced.",
    "Trump renamed the San Bernardino National Forest after John Wayne.",
    "John Bolton jailed six months for mishandling classified material.",
    "Reuters: China tested satellite-based missile interception.",
    "Boat sank off Tunisia; 23 migrants died, including four children.",
    "World Chess Championship: Gukesh drew with Sindarov.",
    "Syria’s president in Qatar for Doha Forum; Iran targets US bases.",
    "F1 finale in Abu Dhabi: Isack Hadjar took his maiden pole.",
    "SpaceX’s Falcon 9 launch of 32 Eutelsat satellites pushed to Monday.",
    "Australia heatwave: temperatures above 40°C across much of the east.",
]


def draw_footer(canvas):
    """Navy strip along the bottom: thirteen shorter items in two columns."""
    top = 772
    canvas.rectangle([28, top, PAGE - 28, PAGE - 28], fill=NAVY)
    canvas.text((48, top + 12), "ALSO TODAY",
                font=typeface(SANS_BOLD, 15), fill=BG)
    canvas.line([48, top + 36, PAGE - 48, top + 36],
                fill=FOOTER_RULE, width=1)

    item_font = typeface(SANS, 12)
    columns = [48, 532]
    for index, item in enumerate(ALSO_TODAY):
        line = "•  " + item
        if canvas.textlength(line, font=item_font) > 468:
            print(f"WARNING: footer item too wide ({index}): {item}",
                  file=sys.stderr)
        canvas.text((columns[index % 2], top + 46 + (index // 2) * 24),
                    line, font=item_font, fill=FOOTER_TEXT)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (PAGE, PAGE), BG)
    canvas = ImageDraw.Draw(img)

    draw_frame(canvas)
    draw_masthead(canvas)
    below_lead = draw_lead(canvas)
    grid_top = below_lead + 22
    band_top = draw_story_grid(canvas, grid_top)
    rule(canvas, band_top, width=2)
    draw_wide_story(canvas, band_top)
    draw_footer(canvas)

    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
