"""Frame-accurate review assembly helpers. Production data stays outside Git."""
from decimal import Decimal
from bisect import bisect_right
from functools import lru_cache
from .templates import caption_layout, font


def check_cut(cut):
    """Verify a gap-free edit. Start frames are inclusive, ends exclusive."""
    cursor = 0
    ids = set()
    for shot in cut['shots']:
        if (shot['id'] in ids or shot['start_frame'] != cursor
                or shot['end_frame'] <= cursor):
            raise ValueError('Invalid or duplicate shot at frame %s' % cursor)
        ids.add(shot['id'])
        cursor = shot['end_frame']
    if cursor != cut['frames']:
        raise ValueError('Incomplete edit')
    end = 0
    for cap in cut['captions']:
        if not (end <= cap['in_cs'] < cap['out_cs']
                and cap['out_cs'] * cut['fps'] <= cursor * 100):
            raise ValueError('Caption outside the edit or overlapping at %s' % cap)
        caption_layout(tuple(cap['text'].split()))
        end = cap['out_cs']
    words = lambda section: ' '.join(x['text'] for x in cut[section]).split()
    if words('captions') != words('dialogue'):
        raise ValueError('Spoken and caption words do not match')


def phrases(line, width=55):
    """Choose readable breaks with a preference for punctuation."""
    words = line.split()
    @lru_cache(None)
    def best(i):
        if i == len(words):
            return 0, []
        choices = []
        for j in range(i + 1, len(words) + 1):
            span = ' '.join(words[i:j])
            if len(span) > width and j > i + 1:
                break
            try:
                caption_layout(tuple(words[i:j]))
            except ValueError:
                continue
            cost, rest = best(j)
            pause = 0 if span.rstrip('”’').endswith(('.', '?', '!', '…', ',')) else 150
            choices.append((cost + 520 + (len(span)-39)**2 + pause, [span] + rest))
        if not choices:
            raise ValueError('Word exceeds caption area')
        return min(choices, key=lambda x: x[0])
    return best(0)[1]


def wrap(text):
    """Avoid a stranded word on a second line. Reuse the broadcast font and safe width."""
    words = text.split()
    size, rows = caption_layout(tuple(words))
    if len(rows) == 1:
        return size, rows
    length = font(size).getlength
    candidates = [(' '.join(words[:i]), ' '.join(words[i:])) for i in range(1, len(words))]
    def cost(pair):
        first, last = pair
        return abs(length(first) - length(last)) - (80 if first[-1] in ',.!?' else 0)
    return size, min((v for v in candidates if max(map(length, v)) <= 900), key=cost)


def make_caps(line, anchors=None):
    """Use timed word offsets when supplied, otherwise estimate draft timing."""
    a, b = line['start_cs'], line['speech_end_cs']
    words = line['text'].split()
    if anchors:
        bounds = [0] + [n for n, _ in anchors] + [len(words)]
        parts = [' '.join(words[i:j]) for i, j in zip(bounds, bounds[1:])]
        starts = [a] + [a + offset for _, offset in anchors]
    else:
        parts = phrases(line['text'])
        weight = [len(part)+3 for part in parts]
        starts = [a + round((b-a)*sum(weight[:i])/sum(weight)) for i in range(len(parts))]
    return [dict(cue=line['id'], text=p, in_cs=x, out_cs=y)
            for p, x, y in zip(parts, starts, starts[1:] + [b])]


def map_frame(frame, fps, segments):
    """Follow picture at the same rate as an edited voice take, including handles."""
    t = frame / fps
    k = max(0, bisect_right([s['at'] for s in segments], t)-1)
    s = segments[k]
    return round((s['src']+(t-s['at'])*s['rate'])*fps)


def margin(winner, loser):
    """Use exact score strings rather than binary floating point."""
    return format(Decimal(winner)-Decimal(loser), '.2f')
