"""Reusable broadcast templates, drawn at 1080 x 1920 with editable text.

Every template takes (ctx, spec, t) where t is seconds since the shot began and
returns (RGB image, settled). settled=True means later frames are identical, so the
renderer may cache it. ctx carries brand colours, data, photos and timing helpers.
"""
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONTS = Path(__file__).resolve().parent.parent / 'assets/fonts'   # vendored DejaVu, see DejaVu-LICENSE.txt
SAFE_BOTTOM = 1640          # graphics stay above the caption band
NAVY, BURG, GOLD, IVORY, SLATE = '#0B1527', '#621627', '#E4B55E', '#FFF3D8', '#52647B'
PANEL = '#14223A'


@lru_cache(None)
def font(size, serif=False):
    return ImageFont.truetype(str(FONTS / ('DejaVuSerif-Bold.ttf' if serif else 'DejaVuSans-Bold.ttf')), size)


def text(img, xy, s, size, fill=IVORY, serif=False, limit=960, anchor='mm'):
    d = ImageDraw.Draw(img)
    while size > 22 and d.textlength(s, font=font(size, serif)) > limit:
        size -= 1
    if d.textlength(s, font=font(size, serif)) > limit:
        raise ValueError(f'Text exceeds safe width: {s}')
    d.text(xy, s, font=font(size, serif), anchor=anchor, fill=fill)
    return size


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def num(value, p, places=2, comma=True):
    v = D(str(value)) * D(str(round(p, 4)))
    q = D(1).scaleb(-places)
    v = v.quantize(q)
    return f'{v:,.{places}f}' if comma else f'{v:.{places}f}'


def base(header='ONEONTA', marker='WEEK 15', sub=None):
    img = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(img)
    # Soft vertical vignette keeps the navy from reading flat on phones.
    for y in range(0, H, 8):
        k = abs(y - H * 0.45) / H
        d.rectangle((0, y, W, y + 8), fill=_mix(NAVY, '#050A14', min(1, k * 1.3)))
    d.rectangle((0, 0, W, 170), fill=BURG)
    d.line((0, 170, W, 170), GOLD, 5)
    text(img, (60, 92), header, 66, IVORY, True, 600, 'lm')
    text(img, (W - 60, 92), marker, 40, GOLD, False, 420, 'rm')
    if sub:
        text(img, (60, 250), sub, 40, GOLD, False, 960, 'lm')
        d.line((60, 292, W - 60, 292), SLATE, 2)
    return img


def _mix(a, b, k):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def card(img, box, hot=False, fill=PANEL):
    ImageDraw.Draw(img).rounded_rectangle(box, 22, fill=BURG if hot else fill,
                                          outline=GOLD if hot else SLATE, width=5 if hot else 3)


def bar(img, box, frac, color=GOLD, back='#243552'):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    r = (y1 - y0) // 2
    d.rounded_rectangle(box, r, fill=back)
    if frac > 0.002:
        d.rounded_rectangle((x0, y0, max(x0 + 2 * r, x0 + (x1 - x0) * frac), y1), r, fill=color)


def big_stat(img, y, value, label, size=210, color=GOLD):
    text(img, (W // 2, y), value, size, color, True, 960)
    text(img, (W // 2, y + size // 2 + 50), label, 40, IVORY, False, 960)


def gold_frame(img, box, w=6):
    ImageDraw.Draw(img).rectangle((box[0] - w, box[1] - w, box[2] + w, box[3] + w), outline=GOLD, width=w)


def fit(photo, w, h, zoom=1.0, focus=(0.5, 0.35), cover=False):
    """Fit (contain) or fill (cover) a photo into w x h with a gentle push-in."""
    pw, ph = photo.size
    s = (max if cover else min)(w / pw, h / ph) * zoom
    im = photo.resize((max(1, round(pw * s)), max(1, round(ph * s))), Image.LANCZOS)
    if im.width > w or im.height > h:
        cx = min(max(im.width * focus[0] - w / 2, 0), max(im.width - w, 0))
        cy = min(max(im.height * focus[1] - h / 2, 0), max(im.height - h, 0))
        im = im.crop((round(cx), round(cy), round(cx) + min(w, im.width), round(cy) + min(h, im.height)))
    return im


# ---------------------------------------------------------------- templates

def title(ctx, s, t):
    img = base('ONEONTA', 'PLAYOFFS AFTER DARK')
    d = ImageDraw.Draw(img)
    a = ease(t / 0.5)
    for y in (560, 1260):
        d.line((540 - 440 * a, y, 540 + 440 * a, y), GOLD, 4)
        d.polygon([(540, y - 14), (554, y), (540, y + 14), (526, y)], fill=GOLD)
    text(img, (540, 470), 'EPISODE 2', 58, GOLD)
    for i, line in enumerate(('2026-27 RECAP', 'AND WILDCARD', 'STATUS UPDATE')):
        text(img, (540, 720 + 165 * i), line, 112, IVORY, True, 940)
    text(img, (540, 1360), 'ONEONTA DEGENERATES', 44, GOLD)
    text(img, (540, 1430), 'ZERO CLASS. MAXIMUM ANALYTICS.', 34, IVORY)
    return img, t > 0.5


def byes(ctx, s, t):
    a, z = ctx.team('Lyle'), ctx.team('EZ')
    img = base('ONEONTA', 'WEEKS 1–14', 'FIRST-ROUND BYES  ·  REGULAR SEASON')
    r = ctx.since(s, 'reveal', t)
    p = ease(r / 0.8) if r is not None else 0
    for i, tm in enumerate((a, z)):
        x = 290 + 500 * i
        card(img, (x - 230, 380, x + 230, 1080), hot=(i == 0 and p > 0))
        text(img, (x, 450), f"#{tm['seed']} SEED", 40, GOLD)
        text(img, (x, 580), tm['name'].upper(), 96, IVORY, True, 420)
        text(img, (x, 730), '–'.join(tm['record'].split('-')[:2]), 120, IVORY, True, 420)
        ImageDraw.Draw(img).line((x - 170, 830, x + 170, 830), GOLD, 2)
        text(img, (x, 900), 'POINTS FOR', 34, IVORY)
        text(img, (x, 980), num(tm['pf'], p) if p else '—', 64, GOLD, False, 420)
    if p:
        gap = D(a['pf']) - D(z['pf'])
        text(img, (540, 1230), 'LEAGUE-HIGH SCORING', 46, IVORY)
        text(img, (540, 1380), f'+{num(gap, p)}', 170, GOLD, True)
        text(img, (540, 1500), 'LYLE OVER EZ, POINTS FOR', 40, IVORY)
    else:
        text(img, (540, 1300), 'BOTH 12–2  ·  BOTH ON BYE', 52, GOLD)
    return img, r is not None and r > 0.8


def sos(ctx, s, t):
    img = base('ONEONTA', 'WEEKS 1–14', 'STRENGTH OF SCHEDULE  ·  EASIEST → HARDEST')
    rows = ctx.schedule()
    avg = ctx.league_avg()
    p = ease(t / 1.2)
    d = ImageDraw.Draw(img)
    text(img, (60, 325), 'OPPONENT POINTS PER GAME (ACTUAL)', 32, IVORY, False, 960, 'lm')
    x0, x1, top, step = 300, 900, 400, 102
    scale = 160.0
    for i, (val, name) in enumerate(rows):
        y = top + i * step
        hot = name == 'Lyle'
        if hot:
            d.rounded_rectangle((40, y - 8, W - 40, y + 72), 16, fill=BURG, outline=GOLD, width=3)
        text(img, (60, y + 32), f'{i + 1}', 36, GOLD if hot else SLATE, False, 60, 'lm')
        text(img, (110, y + 32), name.upper(), 40, IVORY, False, 180, 'lm')
        frac = float(val) / scale * ease((t - i * 0.06) / 0.9)
        bar(img, (x0, y + 14, x1, y + 50), frac, GOLD if hot else '#8A97AB', '#1B2A45')
        text(img, (W - 60, y + 32), f'{val:.2f}', 38, GOLD if hot else IVORY, False, 160, 'rm')
    ax = x0 + (x1 - x0) * float(avg) / scale
    if p > 0.6:
        for y in range(top - 20, top + 10 * step, 22):
            d.line((ax, y, ax, y + 11), IVORY, 3)
        text(img, (ax, top - 42), f'LEAGUE AVG {avg:.2f}', 30, IVORY, False, 400)
    lyle = rows[0][0]
    text(img, (540, 1490), f'−{avg - lyle:.2f}', 120, GOLD, True)
    text(img, (540, 1585), f'LYLE {lyle:.2f} vs LEAGUE {avg:.2f} PER GAME', 36, IVORY)
    return img, t > 2.0


def photo(ctx, s, t):
    img = base('ONEONTA', 'FROM THE ARCHIVE')
    pic = ctx.photo(s['photo'])
    box_h = 1200 if s.get('banner') else 1300
    im = fit(pic, 900, box_h, zoom=1.0 + 0.04 * min(t / 6, 1))
    x, y = (W - im.width) // 2, 230 + (box_h - im.height) // 2
    img.paste(im, (x, y))
    gold_frame(img, (x, y, x + im.width, y + im.height))
    if s.get('tag'):
        text(img, (540, 200 + box_h + 110), s['tag'], 34, GOLD, False, 960)
    if s.get('banner'):
        lower(img, 1340, s['banner'], None, big=True)
    return img, t >= 6


def twoup(ctx, s, t):
    img = base('ONEONTA', 'BYE WEEK')
    p = ease(t / 0.6)
    for i, key in enumerate(s['photos']):
        im = fit(ctx.photo(key), 470, 900, cover=True, focus=(0.5, 0.3))
        x = 45 + 520 * i
        y = round(300 + 40 * (1 - p))
        img.paste(im, (x, y))
        gold_frame(img, (x, y, x + im.width, y + im.height), 5)
        text(img, (x + 235, y + 960), key.upper(), 56, IVORY, True, 460)
    text(img, (540, 1380), 'PEDICURES', 120, GOLD, True)
    text(img, (540, 1500), s.get('tag', ''), 32, IVORY)
    return img, t > 0.6


def james(ctx, s, t):
    img = base('ONEONTA', 'REGULAR SEASON', 'THE OFFENSIVE WEAPON  ·  JAMES')
    f = ctx.facts
    p = ease(t / 0.7)
    big_stat(img, 560, num(f['james_high']['score'], p), f"SEASON-HIGH SCORE  ·  WEEK {f['james_high']['week']} vs JAY")
    r = ctx.since(s, 'reveal', t)
    if r is not None:
        q = ease(r / 0.8)
        rec = f['td_record']
        for i, (n, who, sub, hot) in enumerate(((rec['james'], 'JAMES', 'WEEK 14, 2026', True),
                                                 (rec['record'], rec['holder'], f"WEEK {rec['record_week']}, {rec['record_season']} · LEAGUE RECORD", False))):
            y = 1000 + 230 * i
            card(img, (60, y, W - 60, y + 190), hot)
            text(img, (110, y + 70), who, 46, IVORY, False, 520, 'lm')
            text(img, (110, y + 140), sub, 30, GOLD, False, 620, 'lm')
            text(img, (W - 110, y + 95), f'{round(n * q)} TD', 86, GOLD if hot else IVORY, True, 320, 'rm')
        text(img, (540, 1540), 'ONE TOUCHDOWN SHY', 58, GOLD, True)
        return img, r > 1.0
    return img, False


def jay(ctx, s, t):
    f = ctx.facts['jay_low']
    img = base('ONEONTA', 'REGULAR SEASON', 'THE STATISTICAL BASEMENT  ·  JAY')
    p = ease(t / 0.7)
    big_stat(img, 600, num(f['score'], p), f"LOWEST SINGLE-WEEK SCORE  ·  WEEK {f['week']}")
    card(img, (240, 1000, 840, 1240))
    text(img, (540, 1080), f"{f['tds']}", 110, GOLD, True)
    text(img, (540, 1180), 'TOUCHDOWNS', 40, IVORY)
    return img, t > 1.0


def chad(ctx, s, t):
    img = base('ONEONTA', 'WEEKS 1–14', 'THE STATISTICAL BASEMENT  ·  CHAD')
    p = ease(t / 0.7)
    rows = sorted((D(x['pf']), x['name']) for x in ctx.data['teams'])[:3]
    big_stat(img, 560, num(rows[0][0], p), 'LOWEST POINTS FOR  ·  2026 SEASON')
    text(img, (60, 960), 'FEWEST POINTS FOR', 34, GOLD, False, 960, 'lm')
    for i, (v, n) in enumerate(rows):
        y = 1010 + 130 * i
        card(img, (60, y, W - 60, y + 110), i == 0)
        text(img, (110, y + 55), n.upper(), 46, IVORY, False, 500, 'lm')
        text(img, (W - 110, y + 55), f'{v:,.2f}', 50, GOLD, False, 400, 'rm')
    return img, t > 1.0


def rabbbb(ctx, s, t):
    img = base('ONEONTA', 'WEEKS 1–14', 'THE SCHEDULE STRIKES BACK')
    rows = [(ctx.team('Rabbbb'), 'MISSED PLAYOFFS', True), (ctx.team('Jay'), 'PLAYOFFS · #6', False),
            (ctx.team('Nick'), 'PLAYOFFS · #5', False)]
    for i, (tm, tag, hot) in enumerate(rows):
        y = 380 + 300 * i
        a = ease((t - 0.2 * i) / 0.5)
        if a <= 0:
            continue
        card(img, (60, y, W - 60, y + 250), hot)
        text(img, (110, y + 80), tm['name'].upper(), 64, IVORY, True, 520, 'lm')
        text(img, (110, y + 170), f"{'–'.join(tm['record'].split('-')[:2])}  ·  {tag}", 36, GOLD, False, 560, 'lm')
        text(img, (W - 110, y + 105), num(tm['pf'], a), 70, GOLD if hot else IVORY, False, 360, 'rm')
        text(img, (W - 110, y + 180), 'POINTS FOR', 28, IVORY, False, 360, 'rm')
    text(img, (540, 1380), 'OUTSCORED TWO PLAYOFF TEAMS', 50, GOLD, True)
    text(img, (540, 1460), 'STILL WON FOUR GAMES', 40, IVORY)
    return img, t > 1.2


def curse(ctx, s, t):
    pic = fit(ctx.photo(s['photo']), W, H, cover=True, focus=(0.5, 0.3), zoom=1.0 + 0.03 * min(t / 5, 1))
    img = Image.new('RGB', (W, H), NAVY)
    img.paste(pic, ((W - pic.width) // 2, (H - pic.height) // 2))
    shade = Image.new('RGB', (W, H), '#050A14')
    img = Image.blend(img, shade, 0.55)
    d = ImageDraw.Draw(img)
    a = ease(t / 0.5)
    y0 = 1120
    d.rectangle((40, y0, W - 40, y0 + 380), fill=BURG, outline=GOLD, width=6)
    d.rectangle((58, y0 + 18, W - 58, y0 + 362), outline=GOLD, width=2)
    text(img, (540, y0 + 120), 'THE RICKY CURSE', round(110 * (0.85 + 0.15 * a)), GOLD, True, 940)
    text(img, (540, y0 + 235), 'STATUS: ACTIVE  ·  SINCE WEEK 1', 40, IVORY)
    text(img, (540, y0 + 310), 'SATIRE · NO CARS WERE ACTUALLY KEYED', 28, IVORY)
    return img, t > 5


def lemdaddy(ctx, s, t):
    tm = ctx.team('LemDaddy')
    f = ctx.facts['lem_w1']
    img = base('ONEONTA', 'WEEKS 1–14', 'TOUGHEST SCHEDULE  ·  LEMDADDY')
    p = ease(t / 0.7)
    big_stat(img, 520, num(D(tm['pa']) / 14, p), 'OPPONENT POINTS PER GAME  ·  #10 OF 10')
    text(img, (540, 850), f"RECORD {'–'.join(tm['record'].split('-')[:2])}", 56, IVORY, True)
    r = ctx.since(s, 'reveal', t)
    if r is not None:
        q = ease(r / 0.7)
        card(img, (60, 1000, W - 60, 1560))
        text(img, (540, 1060), f"WEEK {f['week']}", 38, GOLD)
        for i, (n, v) in enumerate((('JAMES', f['james']), ('LEMDADDY', f['lem']))):
            y = 1150 + 110 * i
            text(img, (120, y), n, 50, IVORY, False, 480, 'lm')
            text(img, (W - 120, y), num(v, q), 60, GOLD if i == 0 else IVORY, False, 400, 'rm')
        text(img, (540, 1440), f"MARGIN {num(f['margin'], q)}", 76, GOLD, True)
        return img, r > 1
    return img, False


def margin(ctx, s, t):
    f = ctx.facts['margin']
    img = base('ONEONTA', f"WEEK {f['week']}", 'RICKY MAKES HISTORY')
    for i, (n, v) in enumerate(((f['winner'], f['w']), (f['loser'], f['l']))):
        x = 290 + 500 * i
        card(img, (x - 230, 360, x + 230, 760), i == 1)
        text(img, (x, 450), 'WIN' if i == 0 else 'LOSS', 36, GOLD)
        text(img, (x, 560), n.upper(), 80, IVORY, True, 420)
        text(img, (x, 680), v, 76, GOLD, False, 420)
    a = ease((t - 0.4) / 0.5)
    if a > 0:
        size = round(320 * (1.25 - 0.25 * a))
        text(img, (540, 1060), '0.02', size, GOLD, True, 1000)
        text(img, (540, 1300), 'SMALLEST MARGIN', 70, IVORY, True)
        text(img, (540, 1390), 'IN LEAGUE HISTORY', 70, IVORY, True)
        text(img, (540, 1490), 'PER THE LEAGUE RECORD BOOK', 32, GOLD)
    return img, t > 1.0


def status(ctx, s, t):
    img = base('ONEONTA', 'WEEK 15', 'WILDCARD STATUS  ·  ' + ctx.snapshot_label)
    a = ease(t / 0.5)
    games = (('James', 'Jay'), ('Scott', 'Nick'))
    for i, (x, y_) in enumerate(games):
        y = 450 + 380 * i
        card(img, (60, y, W - 60, y + 320))
        t1, t2 = ctx.team(x), ctx.team(y_)
        w = {x['name']: x for x in ctx.data['wildcard']}
        done = w[x].get('final')
        text(img, (540, y + 70), 'WILDCARD · FINAL' if done else 'WILDCARD · MNF PENDING', 32, GOLD)
        text(img, (300, y + 180), f"#{t1['seed']} {t1['name'].upper()}", 64, IVORY, True, 420)
        text(img, (540, y + 180), 'vs', 40, GOLD)
        text(img, (780, y + 180), f"#{t2['seed']} {t2['name'].upper()}", 64, IVORY, True, 420)
    text(img, (540, 1300), 'TWO MATCHUPS', 70, GOLD, True)
    text(img, (540, 1390), 'FIGHTING FOR THEIR LIVES', 46, IVORY)
    return img, a >= 1


def matchup(ctx, s, t):
    left, right = ctx.game(s['game'])
    img = base('ONEONTA', 'WEEK 15', 'WILDCARD  ·  ' + ctx.snapshot_label)
    p = ease(t / 0.8)
    for i, side in enumerate((left, right)):
        tm = ctx.team(side['name'])
        x = 290 + 500 * i
        lead = D(side['actual']) > D((right if i == 0 else left)['actual'])
        card(img, (x - 230, 340, x + 230, 940), lead)
        text(img, (x, 410), f"#{tm['seed']}  ·  {'–'.join(tm['record'].split('-')[:2])}", 36, GOLD)
        text(img, (x, 510), side['name'].upper(), 80, IVORY, True, 420)
        text(img, (x, 640), num(side['actual'], p), 96, IVORY, True, 420)
        text(img, (x, 715), 'FINAL' if side.get('final') else ('DONE · 0 LEFT' if not side['remaining'] else 'LIVE'), 30, GOLD)
        ImageDraw.Draw(img).line((x - 170, 760, x + 170, 760), GOLD, 2)
        text(img, (x, 820), f"PROJ {side['projection']}", 42, IVORY, False, 420)
        text(img, (x, 890), f"{side['odds']}%", 56, GOLD, False, 420)
    text(img, (540, 1000), 'YAHOO WIN PROBABILITY (SNAPSHOT)', 30, IVORY)
    bar(img, (80, 1040, 1000, 1080), left['odds'] / 100 * p)
    gap = D(left['actual']) - D(right['actual'])
    edge = D(left['projection']) - D(right['projection'])
    lead_name = left['name'] if gap > 0 else right['name']
    proj_name = left['name'] if edge > 0 else right['name']
    text(img, (540, 1190), f'{abs(gap):.2f}', 140, GOLD, True)
    if left.get('final'):
        text(img, (540, 1290), f'{lead_name.upper()} WINS  ·  FINAL', 34, IVORY)
    else:
        text(img, (540, 1290), f'{lead_name.upper()} LEADS NOW  ·  {proj_name.upper()} +{abs(edge):.2f} PROJECTED', 34, IVORY)
    y = 1370
    d = ImageDraw.Draw(img)
    d.line((60, y - 20, W - 60, y - 20), SLATE, 2)
    for i, side in enumerate((left, right)):
        text(img, (60, y + 30 + 70 * i), f"{side['name'].upper()} LEFT:", 30, GOLD, False, 230, 'lm')
        text(img, (300, y + 30 + 70 * i), '  ·  '.join(side['remaining']) or 'NOBODY', 32, IVORY, False, 720, 'lm')
    if s['game'] == 'james_jay':
        text(img, (540, y + 200), f"JOSH ALLEN: {ctx.data['allen']}  ·  HEAVY LIFTING", 36, GOLD)
    return img, t > 1.0


def mahomes(ctx, s, t):
    img = base('ONEONTA', 'WEEK 15', 'MONDAY NIGHT SPOTLIGHT')
    a = ease(t / 0.5)
    d = ImageDraw.Draw(img)
    r = 330 * (0.9 + 0.1 * a)
    d.ellipse((540 - r, 760 - r, 540 + r, 760 + r), fill='#1B2A45', outline=GOLD, width=6)
    text(img, (540, 700), 'MAHOMES', 120, GOLD, True, 640)
    text(img, (540, 830), 'MONDAY NIGHT', 46, IVORY)
    text(img, (540, 1200), "SCOTT'S REMAINING STARTERS", 34, GOLD)
    scott = next(x for x in ctx.data['wildcard'] if x['name'] == 'Scott')
    text(img, (540, 1280), '  ·  '.join(scott['remaining']), 46, IVORY)
    nick = next(x for x in ctx.data['wildcard'] if x['name'] == 'Nick')
    gap, edge = D(nick['actual']) - D(scott['actual']), D(scott['projection']) - D(nick['projection'])
    lead = f'NICK LEADS BY {gap:.2f}' if gap > 0 else f'SCOTT LEADS BY {-gap:.2f}'
    text(img, (540, 1400), f'{lead}  ·  SCOTT PROJECTED +{edge:.2f}', 32, IVORY)
    if ctx.data.get('mahomes_projection'):
        text(img, (540, 1470), f"MAHOMES PROJ {ctx.data['mahomes_projection']}  ·  NICK HAS NOBODY LEFT", 30, GOLD)
    return img, t > 0.5


def picks(ctx, s, t):
    img = base('ONEONTA', 'WEEK 15', "RICKY'S PICKS")
    rows = [(x, 'FINAL' if x.get('final') else ('RAZOR THIN' if x['odds'] < 60 else 'MNF PENDING · PROJECTED'))
            for x in ctx.data['wildcard'] if x['name'] in ctx.data['picks']]
    for i, (side, tag) in enumerate(sorted(rows, key=lambda r: r[0]['odds'])):
        y = 420 + 420 * i
        a = ease((t - 0.3 * i) / 0.6)
        card(img, (60, y, W - 60, y + 360), True)
        text(img, (110, y + 90), side['name'].upper(), 96, IVORY, True, 520, 'lm')
        text(img, (W - 110, y + 90), f"{side['odds']}%", 96, GOLD, True, 360, 'rm')
        text(img, (110, y + 190), tag, 38, GOLD, False, 600, 'lm')
        bar(img, (110, y + 250, W - 110, y + 290), side['odds'] / 100 * a)
    text(img, (540, 1340), 'THE FINAL SCUMBAGS', 54, IVORY, True)
    text(img, (540, 1420), 'YAHOO ODDS AS OF ' + ctx.snapshot_label, 30, GOLD)
    return img, t > 1.0


def endslate(ctx, s, t):
    img = Image.new('RGB', (W, H), BURG)
    d = ImageDraw.Draw(img)
    d.rectangle((40, 40, W - 40, H - 40), outline=GOLD, width=5)
    d.rectangle((58, 58, W - 58, H - 58), outline=GOLD, width=2)
    crest = ctx.photo('Crest')
    im = fit(crest, 760, 1350)
    img.paste(im, ((W - im.width) // 2, 140))
    text(img, (540, 1610), 'NEXT UPDATE', 40, IVORY)
    text(img, (540, 1700), 'END OF PLAYOFF ROUND 1', 58, GOLD, True)
    text(img, (540, 1800), ctx.disclosures[1], 24, IVORY, False, 920)
    return img, True


# ---------------------------------------------------------------- overlays

def lower(img, y, top, bottom, big=False):
    d = ImageDraw.Draw(img)
    h = 190 if big else 230
    d.rectangle((0, y, W, y + h), fill=BURG)
    d.line((0, y, W, y), GOLD, 5)
    if big:
        text(img, (540, y + h // 2), top, 110, IVORY, True, 980)
    else:
        text(img, (54, y + 85), top, 62, IVORY, True, 970, 'lm')
        if bottom:
            text(img, (54, y + 160), bottom, 38, GOLD, False, 970, 'lm')


DISCLOSURE = 'AI-GENERATED VOICE & LIKENESS  ·  SATIRE'
DISCLOSURE_FULL = "Host voice and likeness are AI-generated with the host's consent. Satire."


def host_labels(source, voice):
    """Keep the likeness disclosure accurate for both the host strip and the slate."""
    if source == 'camera':
        if voice != 'host-performance':
            raise ValueError('Camera footage requires the recorded performance')
        return ('ON CAMERA  ·  NO AI LIKENESS  ·  SATIRE',
                'Ricky on camera with his recorded voice. No AI likeness. Satire.')
    if source != 'synthetic':
        raise ValueError('Unknown host source')
    if voice == 'host-performance':
        return ('RECORDED VOICE  ·  AI LIKENESS  ·  SATIRE',
                'Recorded voice. AI likeness used with the host’s consent. Satire.')
    return DISCLOSURE, DISCLOSURE_FULL


def disclosure(img, label=DISCLOSURE):
    """Keep the host label visible on every A-roll shot."""
    d = ImageDraw.Draw(img)
    f = font(24)
    w = d.textlength(label, font=f)
    d.rounded_rectangle((24, 24, 24 + w + 32, 70), 10, fill=NAVY, outline=GOLD, width=2)
    d.text((40, 47), label, font=f, anchor='lm', fill=IVORY)


def rail(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1430, W, H), fill=NAVY)
    d.line((0, 1430, W, 1430), GOLD, 3)
    text(img, (540, 1500), 'ZERO CLASS. MAXIMUM ANALYTICS.', 30, GOLD)


@lru_cache(maxsize=512)
def caption_layout(words):
    """Keep all words inside the two-line caption box at a readable size."""
    for size in range(46, 39, -1):
        f = font(size)
        lines = []
        for word in words:
            if lines and f.getlength(lines[-1] + ' ' + word) <= 900:
                lines[-1] += ' ' + word
            else:
                lines.append(word)
        if 1 <= len(lines) <= 2 and all(f.getlength(line) <= 900 for line in lines):
            return size, tuple(lines)
    raise ValueError('Caption exceeds two lines. Split the timed cue before encoding.')


def caption(img, words):
    d = ImageDraw.Draw(img)
    size, lines = caption_layout(tuple(words))
    f = font(size)
    h = 30 + 60 * len(lines)
    y = 1790 - h
    d.rounded_rectangle((54, y, W - 54, y + h), 18, fill='#070D19', outline=GOLD, width=3)
    for i, line in enumerate(lines):
        d.text((540, y + 45 + 60 * i), line, font=f, anchor='mm', fill=IVORY)


SHOTS = dict(title=title, byes=byes, sos=sos, photo=photo, twoup=twoup, james=james, jay=jay,
             chad=chad, rabbbb=rabbbb, curse=curse, lemdaddy=lemdaddy, margin=margin, status=status,
             matchup=matchup, mahomes=mahomes, picks=picks, endslate=endslate)
