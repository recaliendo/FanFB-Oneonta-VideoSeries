"""Portrait preview cards. Art and type are built at delivery resolution."""
from functools import lru_cache
from decimal import Decimal
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont
from .performance import archive
from .config import require

FONTS = Path('/usr/share/fonts/truetype/dejavu')


@lru_cache(None)
def font(size, serif=False):
    return ImageFont.truetype(str(FONTS/('DejaVuSerifCondensed-Bold.ttf' if serif else
                                         'DejaVuSans-Bold.ttf')),size)


def label(img, xy, txt, size, color, serif=False, limit=930):
    draw = ImageDraw.Draw(img)
    while size>34 and draw.textlength(txt,font=font(size,serif))>limit:
        size -= 1
    require(draw.textlength(txt,font=font(size,serif))<=limit, 'Text exceeds safe width')
    draw.text(xy,txt,font=font(size,serif),anchor='mm',fill=color)


def card(c, kind):
    b = c['brand']
    gold, ivory = b['gold'], b['ivory']
    img = Image.new('RGB',(1080,1920), b['navy'])
    d = ImageDraw.Draw(img)
    d.rectangle((0,0,1080,209),fill=b['burgundy'])
    d.line((0,210,1080,210),gold,6)
    label(img,(540,86),c['series'],84,gold,True)
    label(img,(540,161),c['subtitle'],36,ivory)
    if kind=='title':
        number, _, title = c['title'].partition(': ')
        first, second = title.split(' and ',1) if ' and ' in title else (title, '')
        for y in (584,1192):
            d.line((100,y,980,y),gold,4)
            d.polygon([(540,y-14),(554,y),(540,y+14),(526,y)],fill=gold)
        label(img,(540,480),number.upper(),54,gold)
        label(img,(540,762),first.upper(),104,ivory,True)
        label(img,(540,902),('AND '+second.upper().split(' ')[0]).strip() if second else '',104,ivory,True)
        label(img,(540,1042),second.partition(' ')[2].upper(),104,ivory,True)
        label(img,(540,1304),'ONEONTA DEGENERATES',44,gold)
    elif kind in ('standings','scoring'):
        a, z = c['data']['teams'][:2]
        label(img,(540,397),'FIRST-ROUND BYES',83,ivory,True)
        label(img,(540,500),'REGULAR SEASON   /   WEEKS 1–'+str(c['data']['weeks']),38,gold)
        for i,t in enumerate((a,z)):
            x=300+480*i
            hot = kind=='scoring' and i==0
            d.rounded_rectangle((x-220,620,x+220,1220),22,
                                b['burgundy'] if hot else '#14223A',gold if i==0 else b['slate'],5)
            label(img,(x,713),'SEED  '+str(t['seed']).zfill(2),39,gold)
            label(img,(x,827),t['name'].upper(),85,ivory,True,400)
            label(img,(x,955),'–'.join(t['record'].split('-')[:2]),100,ivory,True,400)
            d.line((x-170,1050,x+170,1050),gold,2)
            label(img,(x,1135),f"{Decimal(t['pf']):,.2f} PF" if kind=='scoring' else 'BYE',51,gold,False,402)
        if kind=='scoring':
            gap=Decimal(a['pf'])-Decimal(z['pf'])
            label(img,(540,1377),f"{a['name'].upper()}   +{gap:.2f}",80,gold,True)
            label(img,(540,1482),'POINTS OVER THE NO. 2 SEED',37,ivory)
        else:
            label(img,(540,1386),'THE TOP TWO SEEDS',49,gold)
    return img


def load_still(path, width, height, tmp):
    # FFmpeg fits the supplied still without changing its aspect.
    out=tmp/'still.png'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(path),
        '-vf',f'scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos',
        '-frames:v','1',str(out)],check=True)
    with Image.open(out) as im:
        return im.convert('RGB')


def frames(c,tmp):
    b=c['brand']
    for start,end,kind,*keys in c['shots']:
        bg=card(c,kind)
        if kind in ('chart','reference'):
            bg=Image.new('RGB',bg.size,b['navy'])
        if kind=='reference':
            sources=archive(c['paths'][keys[0]],end-start,tmp)
        if kind in ('photo','chart'):
            chart=kind=='chart'
            pic=load_still(c['paths'][keys[0]],*( (930,1640) if chart else (600,1110) ),tmp)
            x,y=(1080-pic.width)//2,12 if chart else 280
            canvas=bg.copy()
            canvas.paste(pic,(x,y))
            if chart:
                bg=canvas
            else:
                draw=ImageDraw.Draw(canvas)
                draw.rectangle((x-4,y-4,x+pic.width+4,y+pic.height+4),outline=b['gold'],width=5)
                draw.rectangle((66,1450,1014,1610),b['burgundy'],b['gold'],5)
                label(canvas,(540,1530),c['captions'][-1][2].upper().rstrip('.')+'!',86,b['ivory'],True)
        prev = None
        for frame in range(start,end):
            cue = next((line for a,z,line in c['captions'] if a <= frame < z), '')
            key = (cue, frame if kind=='reference' else min(frame-start,9) if kind=='photo' else 0)
            if prev == key:
                yield cached
                continue
            prev = key
            im=bg.copy()
            if kind=='reference':
                with Image.open(sources[frame-start]) as shot:
                    im.paste(shot,(36,226))
                label(im,(540,119),'FROM THE ARCHIVE',44,b['gold'])
            if kind=='photo':
                im=Image.blend(bg,canvas,min(1,(frame-start+1)/9))
            d=ImageDraw.Draw(im)
            label(im,(540,1836),'EDIT TEST    /    TEMP AUDIO',35,b['gold'])
            for left,right,line in c['captions']:
                if left<=frame<right:
                    d.rounded_rectangle((54,1664,1026,1783),17,b['navy'],b['gold'],3)
                    label(im,(540,1723),line,49,b['ivory'],limit=934)
            cached = im.tobytes()
            yield cached
