#!/usr/bin/env python3
"""Render the Saturday 5 December 2026 world-news edition (1024x1536)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1696
INK = (24, 28, 38); PAPER = (243, 238, 226); CARD = (255, 253, 247)
TEAL = (13, 84, 92); RUST = (190, 74, 38); GOLD = (216, 154, 44)
GREEN = (38, 122, 74); GREY = (92, 96, 104); LINE = (206, 198, 180)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def font(p, s): return ImageFont.truetype(p, s)

# n, region, topic, status, motif, headline, deck
HERO = [
 (1,"AFRICA","GAMBIA","CONFIRMED","ballot","Gambia confirms Saturday count as queues clear by noon",
  "Election officials confirmed ballot boxes sealed in all 7 regions; turnout boards updated hourly, results due after midnight."),
 (2,"EUROPE","KYIV","CONFIRMED","shield","Kyiv confirms intercepts over capital",
  "Debris in 2 districts; 14 feeders restored."),
 (3,"ASIA","FUJIAN","CONFIRMED","ship","Fujian port confirms record Saturday sailings",
  "38 movements; berth use 91%, no holds."),
]
CARDS = [
 (4,"MIDDLE EAST","RIYADH","REPORTED","skyline","Riyadh metro adds Saturday trains","Reports say headways cut to 6 minutes on 2 lines for weekend crowds."),
 (5,"AMERICAS","FORT HOOD","CONFIRMED","flag","Fort Hood confirms scheduled drill","Base confirmed the scheduled Saturday exercise; gates 3 and 5 stay open."),
 (6,"EUROPE","F-16","CLAIM","plane","F-16 sortie claim awaits proof","A claim of 4 extra sorties is flagged CLAIM until flight logs appear."),
 (7,"ASIA","DAM","CLAIM","dam","Dam crack claim checked, not proven","Photos show staining, not a breach; engineers say gauges read normal."),
 (8,"ASIA","REKO","REPORTED","mine","Reko copper talks reported near deal","Reports put the next funding tranche at 3 stages, first due in 2027."),
 (9,"GLOBAL","BTC","REPORTED","coin","Bitcoin holds range into weekend","BTC reported steady as Saturday volume ran 18% below weekday pace."),
 (10,"MIDDLE EAST","DOHA","REPORTED","skyline","Doha forum drafts Saturday communique","Delegates reported a 12-point draft on trade, energy and mediation."),
 (11,"MIDDLE EAST","FUJAIRAH","REPORTED","port","Fujairah bunkering queues ease","Anchorage reports show 9 tankers waiting, down from 15 on Friday."),
 (12,"EUROPE","SAROV","REPORTED","lab","Sarov lab marks research milestone","Reports cite a 40-year archive opened to visiting physicists."),
 (13,"AMERICAS","WALTZ","REPORTED","podium","Waltz remarks reported at security forum","Reports quote a call for 3 allied readiness drills before spring."),
]
ALSO = [
 (14,"MIDDLE EAST","HEZBOLLAH","REPORTED","Border statements reported; no confirmed strike damage."),
 (15,"EUROPE","UKRAINE","CONFIRMED","Ukraine confirms 6 aid convoys crossed before noon."),
 (16,"GLOBAL","ARTEX","CLAIM","Artex token claim flagged until contracts are published."),
 (17,"AFRICA","SAHEL","REPORTED","Aid flights reported into 3 Sahel capitals on Saturday."),
 (18,"ASIA","MONSOON","REPORTED","Late rains reported over 5 coastal districts, rivers steady."),
 (19,"EUROPE","RAIL","CONFIRMED","Night-train operator confirms 2 new Saturday routes."),
 (20,"AMERICAS","STORM","REPORTED","Gulf storm watch reported; landfall odds put at 30%."),
 (21,"OCEANIA","REEF","CONFIRMED","Reef survey confirms coral cover up 4 points this year."),
 (22,"GLOBAL","OIL","REPORTED","Crude reported flat as OPEC delegates arrive for talks."),
 (23,"ASIA","CHIPS","REPORTED","Chip exports reported up 9% on Saturday customs data."),
 (24,"EUROPE","ENERGY","CONFIRMED","Grid operator confirms wind supplied 41% of noon power."),
 (25,"AFRICA","MINING","REPORTED","Copper shipments reported through 2 new rail sidings."),
 (26,"AMERICAS","SPACE","CONFIRMED","Launch provider confirms Saturday window held at T-0."),
 (27,"GLOBAL","HEALTH","REPORTED","Flu cases reported down 12% in weekly sentinel clinics."),
 (28,"ASIA","FISHERIES","REPORTED","Tuna fleet reports 200-tonne Saturday landing at port."),
 (29,"EUROPE","CULTURE","CONFIRMED","Museum confirms 18,000 Saturday visitors, a record."),
 (30,"MIDDLE EAST","WATER","REPORTED","Desalination output reported at 96% of rated capacity."),
 (31,"AMERICAS","SPORT","REPORTED","Saturday fixtures reported sold out at 7 stadiums."),
 (32,"OCEANIA","FIRE","REPORTED","Bushfire crews report 3 fronts contained before dusk."),
 (33,"GLOBAL","CLIMATE","CONFIRMED","Agency confirms November ranked 2nd warmest on record."),
 (34,"ASIA","AVIATION","CONFIRMED","Airline confirms 98% Saturday on-time departures."),
 (35,"EUROPE","MARKETS","REPORTED","Weekend futures reported steady ahead of Monday open."),
 (36,"AFRICA","TECH","REPORTED","Mobile-money volumes reported up 15% year on year."),
]
ALL = HERO + CARDS

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(d, x, y, text, f, fill, maxw, lh, maxlines=9):
    for ln in wrap(d, text, f, maxw)[:maxlines]:
        d.text((x, y), ln, font=f, fill=fill); y += lh
    return y

def pill(d, x, y, label):
    col = {"CONFIRMED": GREEN, "REPORTED": TEAL, "CLAIM": RUST}[label]
    f = font(FB, 11); w = d.textlength(label, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + 19], 9, fill=col)
    d.text((x + 7, y + 3), label, font=f, fill=(255, 255, 255))
    return w

def scene(d, box, motif, seed):
    # draw on a tile and paste, so motif shapes can never spill over text
    x0, y0, x1, y1 = box
    tile = Image.new("RGB", (x1 - x0, y1 - y0), PAPER)
    _scene_draw(ImageDraw.Draw(tile), (0, 0, x1 - x0, y1 - y0), motif, seed)
    d._image.paste(tile, (x0, y0))

def _scene_draw(d, box, motif, seed):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    rng = random.Random(seed)
    sky = [(196, 222, 228), (250, 224, 178), (214, 226, 205), (238, 214, 196)][seed % 4]
    d.rounded_rectangle(box, 10, fill=sky)
    d.ellipse([x1 - 52, y0 + 10, x1 - 18, y0 + 44], fill=GOLD)  # sun
    gy = y1 - max(14, h // 6)
    d.rectangle([x0 + 4, gy, x1 - 4, y1 - 4], fill=(120, 142, 104))
    if motif in ("skyline", "podium", "lab", "ballot"):
        bx = x0 + 10
        while bx < x1 - 26:
            bw = rng.randint(20, 38); bh = rng.randint(h // 3, int(h * 0.62))
            d.rectangle([bx, gy - bh, bx + bw, gy], fill=(70, 84, 104))
            for wy in range(gy - bh + 8, gy - 8, 14):
                for wx in range(bx + 5, bx + bw - 6, 11):
                    if rng.random() < 0.55: d.rectangle([wx, wy, wx + 5, wy + 7], fill=(252, 222, 140))
            bx += bw + 6
        if motif == "ballot":
            d.rounded_rectangle([x0 + w//2 - 34, gy - 46, x0 + w//2 + 34, gy - 6], 6, fill=CARD, outline=INK, width=3)
            d.rectangle([x0 + w//2 - 22, gy - 40, x0 + w//2 + 22, gy - 34], fill=INK)
            d.polygon([(x0 + w//2 - 14, gy - 78), (x0 + w//2 + 14, gy - 78), (x0 + w//2 + 8, gy - 44), (x0 + w//2 - 8, gy - 44)], fill=(255,255,255), outline=INK)
    elif motif in ("ship", "port"):
        d.rectangle([x0 + 4, gy - 8, x1 - 4, y1 - 4], fill=(58, 116, 150))
        for i in range(5):
            yy = gy + 6 + i * 9
            d.line([x0 + 14 + (i % 2) * 22, yy, x0 + 70 + (i % 2) * 22, yy], fill=(190, 220, 235), width=3)
        hx, hy = x0 + w // 4, gy - 26
        d.polygon([(hx, hy), (hx + w // 2, hy), (hx + w // 2 - 26, hy + 30), (hx + 24, hy + 30)], fill=RUST)
        for i, c in enumerate([TEAL, GOLD, GREEN, (90, 90, 160)]):
            d.rectangle([hx + 18 + i * 34, hy - 30, hx + 48 + i * 34, hy - 2], fill=c)
        d.line([hx + w // 2 - 8, hy, hx + w // 2 - 8, hy - 58], fill=INK, width=4)
    elif motif in ("plane", "shield", "flag"):
        cx, cy = x0 + w // 2, y0 + h // 2 - 6
        d.polygon([(cx - 70, cy + 16), (cx + 62, cy - 14), (cx + 78, cy - 2), (cx - 30, cy + 26)], fill=(240, 244, 248), outline=INK)
        d.polygon([(cx - 6, cy + 4), (cx + 26, cy - 40), (cx + 44, cy - 38), (cx + 22, cy + 8)], fill=TEAL)
        d.polygon([(cx - 62, cy + 12), (cx - 84, cy - 22), (cx - 62, cy - 24), (cx - 40, cy + 8)], fill=RUST)
        for i in range(4):
            d.ellipse([cx - 96 - i * 4, cy + 30 + i * 3, cx - 60 - i * 4, cy + 44 + i * 3], fill=(255, 255, 255))
        if motif == "shield":
            d.polygon([(x1 - 58, y1 - 74), (x1 - 24, y1 - 74), (x1 - 24, y1 - 40), (x1 - 41, y1 - 24), (x1 - 58, y1 - 40)], fill=GREEN, outline=(255,255,255))
    elif motif == "dam":
        d.polygon([(x0 + 30, gy), (x0 + 70, y0 + 34), (x1 - 70, y0 + 34), (x1 - 30, gy)], fill=(150, 152, 156), outline=INK)
        d.rectangle([x0 + 4, gy - 4, x1 - 4, y1 - 4], fill=(58, 116, 150))
        for i in range(3):
            xx = x0 + w // 2 - 34 + i * 34
            d.line([xx, y0 + 44, xx, gy - 6], fill=(210, 228, 240), width=7)
    elif motif == "mine":
        for i in range(4):
            d.polygon([(x0 + 16 + i * 8, gy - i * 22), (x1 - 16 - i * 8, gy - i * 22),
                       (x1 - 44 - i * 8, gy - 22 - i * 22), (x0 + 44 + i * 8, gy - 22 - i * 22)],
                      fill=[(168, 118, 78), (150, 100, 64), (132, 86, 54), (112, 72, 46)][i])
        top = min(y0 + 26, gy - 88) if h > 110 else y0 + 8
        d.rectangle([x0 + w//2 - 8, top, x0 + w//2 + 8, max(top + 4, gy - 84)], fill=INK)
        d.line([x0 + w//2, top, x0 + w//2 + 40, top + 16], fill=INK, width=5)
    elif motif == "coin":
        cx, cy, r = x0 + w // 2, y0 + h // 2 - 8, min(w, h) // 3
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(160, 110, 20), width=5)
        d.text((cx, cy), "B", font=font(FB, r), fill=(120, 80, 10), anchor="mm")
        pts = [(x0 + 18 + i * (w - 36) // 6, gy - 10 - int(16 * abs(math.sin(i * 1.3 + seed)))) for i in range(7)]
        d.line(pts, fill=TEAL, width=4)
    else:
        d.ellipse([x0 + w//3, y0 + 24, x0 + 2*w//3, y0 + 24 + h//2], fill=TEAL)

def world_map(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 12, fill=(222, 233, 236), outline=LINE, width=2)
    d.text((x0 + 14, y0 + 10), "WORLD MAP · PIN = STORY No.", font=font(FB, 15), fill=INK)
    # stylised continents as dot clusters (lon/lat-ish blobs)
    blobs = [(-105, 48, 34, 16), (-62, -18, 17, 24), (18, 52, 30, 13), (20, 4, 24, 26),
             (82, 46, 46, 17), (112, 22, 24, 15), (134, -26, 20, 12)]
    rng = random.Random(420)
    for lon, lat, rw, rh in blobs:
        cx = x0 + (lon + 180) / 360 * (x1 - x0); cy = y0 + 44 + (78 - lat) / 150 * (y1 - y0 - 120)
        for _ in range(90):
            px = cx + rng.gauss(0, rw * 0.62); py = cy + rng.gauss(0, rh * 0.62)
            if x0 + 8 < px < x1 - 8 and y0 + 40 < py < y1 - 66:
                d.ellipse([px, py, px + 4, py + 4], fill=(122, 156, 120))
    pins = [(1,-17,13),(2,31,50),(3,119,26),(4,47,25),(5,-98,31),(9,0,20),(10,51,25),(11,56,25),(13,-77,39)]
    for n, lon, lat in pins:
        px = x0 + (lon + 180) / 360 * (x1 - x0); py = y0 + 44 + (78 - lat) / 150 * (y1 - y0 - 120)
        d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=RUST, outline=(255,255,255), width=2)
        d.text((px, py), str(n), font=font(FB, 12), fill=(255,255,255), anchor="mm")
    d.text((x0 + 14, y1 - 54), "Pins: 1 Gambia · 2 Kyiv · 3 Fujian", font=font(FR, 13), fill=INK)
    d.text((x0 + 14, y1 - 32), "4 Riyadh · 5 Fort Hood · 10 Doha", font=font(FR, 13), fill=INK)
    d.text((x0 + 14, y1 - 12), "11 Fujairah · 13 Waltz", font=font(FR, 13), fill=INK)

def main():
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    total = len(HERO) + len(CARDS) + len(ALSO)
    conf = sum(1 for s in ALL if s[3] == "CONFIRMED") + sum(1 for s in ALSO if s[3] == "CONFIRMED")
    claim = sum(1 for s in ALL if s[3] == "CLAIM") + sum(1 for s in ALSO if s[3] == "CLAIM")
    rep = total - conf - claim
    # header (dark band, gold rule, DATE CHECK box right)
    d.rectangle([0, 0, W, 158], fill=(238, 229, 206)); d.rectangle([0, 158, W, 166], fill=RUST)
    d.text((28, 16), "WORLD NEWS · SATURDAY EDITION", font=font(FB, 19), fill=RUST)
    d.text((26, 42), "5 DECEMBER 2026", font=font(FS, 58), fill=INK)
    d.text((28, 116), f"{total} STORIES · 13 SCENES · 6 CONTINENTS · EVERY ITEM DATED TODAY", font=font(FB, 17), fill=TEAL)
    d.rounded_rectangle([742, 18, 996, 142], 10, fill=INK, outline=RUST, width=3)
    d.text((758, 28), "DATE CHECK", font=font(FB, 19), fill=GOLD)
    text_block(d, 758, 54, "Saturday 5 Dec 2026 only. Friday stories excluded; claims flagged, not stated as fact.",
               font(FR, 15), (240, 242, 246), 224, 20, 4)
    # KPI strip: 7 boxes
    kpis = [(str(total), "STORIES"), ("13", "SCENES"), ("6", "CONTINENTS"), (str(conf), "CONFIRMED"),
            (str(rep), "REPORTED"), (str(claim), "CLAIMS FLAGGED"), ("5 DEC", "SATURDAY")]
    kw = (W - 56 - 6 * 8) // 7
    for i, (v, lab) in enumerate(kpis):
        x = 28 + i * (kw + 8)
        d.rounded_rectangle([x, 178, x + kw, 238], 10, fill=TEAL, outline=TEAL, width=2)
        d.text((x + kw // 2, 188), v, font=font(FB, 27), fill=(255, 255, 255), anchor="ma")
        d.text((x + kw // 2, 220), lab, font=font(FB, 10), fill=(190, 220, 222), anchor="ma")
    # hero: big left + two stacked right (asymmetric geometry)
    hy, hh = 250, 296
    n, reg, top, st, motif, head, deck = HERO[0]
    d.rounded_rectangle([28, hy, 612, hy + hh], 14, fill=CARD, outline=LINE, width=2)
    scene(d, (42, hy + 12, 598, hy + 148), motif, 11)
    d.ellipse([42, hy + 158, 78, hy + 194], fill=RUST)
    d.text((60, hy + 176), str(n), font=font(FB, 20), fill=(255,255,255), anchor="mm")
    d.text((88, hy + 160), f"{reg} · {top}", font=font(FB, 15), fill=TEAL)
    pill(d, 500, hy + 158, st)
    y = text_block(d, 88, hy + 182, head, font(FB, 26), INK, 500, 30, 2)
    text_block(d, 42, y + 4, deck, font(FR, 15), GREY, 552, 19, 2)
    for j, s in enumerate(HERO[1:]):
        n, reg, top, st, motif, head, deck = s
        y0 = hy + j * 152
        d.rounded_rectangle([626, y0, 996, y0 + 144], 14, fill=CARD, outline=LINE, width=2)
        scene(d, (638, y0 + 12, 776, y0 + 132), motif, 23 + j * 7)
        scol = {"CONFIRMED": GREEN, "REPORTED": TEAL, "CLAIM": RUST}[st]
        d.text((788, y0 + 12), f"{n} · {reg} · {top} · ", font=font(FB, 11), fill=TEAL)
        sw = d.textlength(f"{n} · {reg} · {top} · ", font=font(FB, 11))
        d.text((788 + sw, y0 + 12), st, font=font(FB, 11), fill=scol)
        yy = text_block(d, 788, y0 + 34, head, font(FB, 19), INK, 196, 23, 3)
        text_block(d, 788, yy + 2, deck, font(FR, 13), GREY, 196, 16, 2)
    # cards left (2x5) + map right column
    cy0 = 560; cw, chh, gap = 318, 112, 8
    for i, s in enumerate(CARDS):
        n, reg, top, st, motif, head, deck = s
        x = 28 + (i % 2) * (cw + gap); y0 = cy0 + (i // 2) * (chh + gap)
        d.rounded_rectangle([x, y0, x + cw, y0 + chh], 12, fill=CARD, outline=LINE, width=2)
        scene(d, (x + cw - 82, y0 + 12, x + cw - 12, y0 + chh - 12), motif, 40 + n)
        d.ellipse([x + 10, y0 + 10, x + 38, y0 + 38], fill=TEAL)
        d.text((x + 24, y0 + 24), str(n), font=font(FB, 15), fill=(255,255,255), anchor="mm")
        scol = {"CONFIRMED": GREEN, "REPORTED": TEAL, "CLAIM": RUST}[st]
        reg = reg.replace("MIDDLE EAST", "MIDEAST")
        d.text((x + 46, y0 + 14), f"{reg} · {top} · ", font=font(FB, 10), fill=TEAL)
        sw = d.textlength(f"{reg} · {top} · ", font=font(FB, 10))
        d.text((x + 46 + sw, y0 + 14), st, font=font(FB, 10), fill=scol)
        yy = text_block(d, x + 12, y0 + 40, head, font(FB, 17), INK, 218, 19, 2)
        text_block(d, x + 12, yy + 1, deck, font(FR, 12), GREY, 218, 14, 2)
    world_map(d, (688, cy0, 996, cy0 + 5 * chh + 4 * gap))
    # ALSO list: 3 columns
    ay = cy0 + 5 * chh + 4 * gap + 16
    d.rectangle([28, ay, 996, ay + 34], fill=TEAL)
    d.text((42, ay + 6), f"ALSO TODAY · {len(ALSO)} MORE STORIES, NUMBERED 14-{total}", font=font(FB, 17), fill=(255,255,255))
    colw = (996 - 28 - 2 * 14) // 3
    for i, (n, reg, top, st, line) in enumerate(ALSO):
        x = 28 + (i % 3) * (colw + 14); y0 = ay + 44 + (i // 3) * 46
        d.ellipse([x, y0 + 2, x + 26, y0 + 28], fill=INK)
        d.text((x + 13, y0 + 15), str(n), font=font(FB, 12), fill=(255,255,255), anchor="mm")
        d.text((x + 32, y0), f"{reg} · {top} · {st}", font=font(FB, 12), fill=TEAL)
        text_block(d, x + 32, y0 + 15, line, font(FR, 13), INK, colw - 36, 15, 2)
    # footer
    fy = H - 92
    d.rectangle([0, fy, W, H], fill=INK)
    text_block(d, 28, fy + 12, "HOW TO READ: CONFIRMED = official confirmation today · REPORTED = attributed reports today · "
               "CLAIM = unverified claim, flagged. No Friday story is presented as Saturday news.",
               font(FR, 14), (230, 234, 240), 720, 18, 3)
    d.text((996, fy + 16), "SAT 5 DEC 2026", font=font(FB, 20), fill=GOLD, anchor="ra")
    d.text((996, fy + 46), f"{total} stories · 13 scenes", font=font(FR, 14), fill=(205,214,224), anchor="ra")
    out = os.environ.get("GEN_OUT", "entry.png")
    img.save(out); print(out, img.size, "stories", total, "conf", conf, "rep", rep, "claim", claim)

if __name__ == "__main__":
    main()
