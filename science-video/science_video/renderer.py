"""Draw themed science lessons with Pillow."""

import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .assets import POSES, THEMES, load_image
from .builtin_art import draw_background, draw_mascot
from .lessons import SAMPLES
from .process import run


@lru_cache(maxsize=2)
def find_font(bold=False):
    # Noto CJK is installed in the first Colab cell; fontconfig resolves its location.
    try:
        face = 'Noto Sans CJK SC:style=' + ('Bold' if bold else 'Regular')
        candidate = run(['fc-match', '-f', '%{file}', face]).strip()
        if Path(candidate).is_file():
            return candidate
    except Exception:
        pass
    for candidate in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                      '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                      '/System/Library/Fonts/PingFang.ttc',
                      '/System/Library/Fonts/STHeiti Light.ttc']:
        if Path(candidate).is_file():
            return candidate
    raise RuntimeError('No font found. Run the installation cell first.')


@lru_cache(maxsize=160)
def get_font(size, bold=False):
    path = find_font(bold)
    return ImageFont.truetype(path, max(8, int(size))) if path else ImageFont.load_default()


def ease(p):
    p=max(0.0,min(1.0,p))
    return p*p*(3-2*p)


class Renderer:
    def __init__(self,background,character,width=1280,height=720,language='en', *, asset_root):
        self.width,self.height,self.s=width,height,width/960
        self.cfg=THEMES[background]
        background_path=Path(asset_root)/background/'background.png'
        im=load_image(background_path) if background_path.is_file() else draw_background(background,width,height)
        ratio=max(width/im.width,height/im.height)
        im=im.resize((math.ceil(im.width*ratio),math.ceil(im.height*ratio)),Image.Resampling.LANCZOS)
        x,y=(im.width-width)//2,(im.height-height)//2
        self.bg=im.crop((x,y,x+width,y+height))
        images={}
        for pose in POSES:
            pose_path=Path(asset_root)/character/(pose+'.png')
            im=load_image(pose_path) if pose_path.is_file() else draw_mascot(character,pose)
            bbox=im.getchannel('A').getbbox()
            images[pose]=im.crop(bbox) if bbox else im.copy()
        factor=min(287*self.s/max(im.width for im in images.values()),335*self.s/max(im.height for im in images.values()))
        self.poses={p:im.resize((max(1,round(im.width*factor)),max(1,round(im.height*factor))),Image.Resampling.LANCZOS) for p,im in images.items()}

    def rect(self,box,fill,r=6,outline=None,width=1):
        self.d.rounded_rectangle(tuple(round(v*self.s) for v in box),radius=max(0,round(r*self.s)),fill=fill,outline=outline,width=max(1,round(width*self.s)))

    def line(self,points,fill='#213e59',width=2):
        self.d.line([tuple(round(v*self.s) for v in p) for p in points],fill=fill,width=max(1,round(width*self.s)))

    def text(self,x,y,value,size=26,color='#243b52',max_width=530,bold=False):
        size=round(size*self.s);f=get_font(size,bold)
        while self.d.textlength(str(value),font=f)>max_width*self.s and size>10*self.s:
            size-=1;f=get_font(size,bold)
        self.d.text((round(x*self.s),round(y*self.s)),str(value),font=f,fill=color,anchor='mm')


class ScienceRenderer(Renderer):
    def card(self, sample, x, y):
        category, _, color = SAMPLES[sample]
        self.rect((x-61,y-42,x+61,y+46),'#ffffff',11,'#bacbd9',2)
        shape = (x-22,y-37,x+22,y+7)
        if sample in ('Rough rock','Glass marble'):
            self.rect(shape,color,21,'#466a82')
        else:
            self.rect(shape,color,5,'#466a82')
        if category == 'Rough':
            for i in range(22):
                xx=x-14+(i*19)%29
                yy=y-28+(i*11)%27
                self.rect((xx,yy,xx+2,yy+2),'#514536',1)
        else:
            self.rect((x-12,y-29,x+8,y-26),'#f5ffff',2)
        self.text(x,y+25,sample,13,max_width=112,bold=True)

    def frame(self, a, b, scene, progress, global_time=0):
        im = self.bg.copy()
        kind = scene['kind']
        pose = self.poses[{'observe':'idle', 'compare':'pointing', 'sort':'pointing',
                           'question':'thinking','feedback':'celebrating'}[kind]]
        im.alpha_composite(pose,(round(158*self.s-pose.width/2),
                                 round((438+2*math.sin(global_time*2))*self.s)-pose.height))
        self.layer = Image.new('RGBA', im.size)
        self.d = ImageDraw.Draw(self.layer)
        self.rect((320,27,939,442),(250,253,255,248),24)
        self.rect((338,43,921,94),self.cfg['color'],15)
        self.text(630,68,scene['heading'],25,'white',545,True)
        self.text(630,130,scene['on_screen'],25,max_width=550,bold=True)
        names = [obj['name'] for obj in scene['objects']]
        if kind == 'sort':
            for left, label in [(346,'Rough'),(633,'Smooth')]:
                self.rect((left,240,left+280,409),'#edf4f9',10,'#b5c8d8',2)
                self.text(left+140,264,label,20,bold=True)
            for i, sample in enumerate(names):
                p = ease((progress-.10-i*.115)/.42)
                x = 408+i*147
                target = [414,558,701,845][i]
                self.card(sample, x+(target-x)*p, 189+(340-189)*p)
        elif kind in ('question','feedback'):
            self.card(names[0],629,240)
            if kind == 'question':
                for x,label in [(480,'Rough'),(779,'Smooth')]:
                    self.rect((x-87,323,x+87,376),'#e1ebf4',13)
                    self.text(x,349,label,26,bold=True)
            else:
                evidence=SAMPLES[names[0]][1]
                self.text(629,352,evidence.capitalize()+'.',23,max_width=540)
        else:
            gap=147 if len(names)==4 else 245
            for i,sample in enumerate(names):
                self.card(sample,629+gap*(i-(len(names)-1)/2),268)
        self.rect((36,450,924,526),(253,254,255,250),15)
        self.text(480,488,scene['narration'],21,max_width=844)
        im.alpha_composite(self.layer)
        return im.convert('RGB')


class CatalogRenderer(ScienceRenderer):
    def wrapped(self, value, x, y, max_width, size, max_lines=3, color='#243b52', bold=False):
        words = value.split()
        for point in range(size, 11, -1):
            font = get_font(round(point*self.s), bold)
            lines = ['']
            for word in words:
                joined = (lines[-1]+' '+word).strip()
                if lines[-1] and self.d.textlength(joined, font=font) > max_width*self.s:
                    lines.append(word)
                else:
                    lines[-1] = joined
            if len(lines) <= max_lines and all(self.d.textlength(line,font=font)<=max_width*self.s for line in lines):
                break
        if len(lines) > max_lines:
            lines = [value]
        for index, line in enumerate(lines):
            self.text(x, y+(index-(len(lines)-1)/2)*(point+5), line, point, color, max_width, bold)

    def frame(self, a, b, scene, progress, global_time=0):
        if scene['kind'] != 'diagram':
            return super().frame(a,b,scene,progress,global_time)
        action = scene['diagram_action']
        im = self.bg.copy()
        pose = self.poses[{'introduce':'idle', 'reveal':'thinking', 'sequence':'pointing',
                           'choose':'thinking', 'explain':'celebrating'}[action]]
        im.alpha_composite(pose, (round(158*self.s-pose.width/2),round(432*self.s)-pose.height))
        self.layer = Image.new('RGBA', im.size)
        self.d = ImageDraw.Draw(self.layer)
        self.rect((320,27,939,439),(250,253,255,248),24)
        self.rect((338,43,921,94),self.cfg['color'],15)
        self.text(630,68,scene['heading'],25,'white',545,True)
        self.wrapped(scene['on_screen'],630,151,540,28,3,bold=True)
        cards = scene['objects']
        num = len(cards)
        if num:
            gap = 16
            width = min(243,(555-(num-1)*gap)/num)
            step = width+gap
            left = 630-(num*width+(num-1)*gap)/2
            visible = num if action=='choose' else min(num,1+int(progress*num*1.45))
            for i in range(visible):
                x = left+i*step
                self.rect((x,226,x+width,357),'#eef5fb',12,'#b0c8e0',2)
                self.wrapped(cards[i]['name'],x+width/2,291,width-20,23,4,bold=True)
            for start,end in scene['actions'][0]['links']:
                if end < visible:
                    x=left+start*step+width+gap/2
                    self.text(x,291,'→',18,self.cfg['color'],22,True)
        else:
            self.text(630,282,'Look. Think. Explain.',32,self.cfg['color'],540,True)
        self.rect((36,446,924,526),(253,254,255,250),15)
        self.wrapped(scene['narration'],480,486,834,20,3)
        im.alpha_composite(self.layer)
        return im.convert('RGB')
