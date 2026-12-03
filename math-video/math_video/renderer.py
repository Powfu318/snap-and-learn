import math
import subprocess
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from .assets import ASSETS, THEMES, POSES, load_image
from .builtin_art import draw_background, draw_mascot
def run(command):
    result = subprocess.run([str(x) for x in command], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-2500:])
    return result.stdout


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

find_font = lru_cache(maxsize=2)(find_font)

@lru_cache(maxsize=160)
def get_font(size, bold=False):
    path = find_font(bold)
    return ImageFont.truetype(path, max(8, int(size))) if path else ImageFont.load_default()


# Final-resolution rendering of the exact-count storyboard contract.
def ease(p):
    p=max(0.0,min(1.0,p))
    return p*p*(3-2*p)


class Renderer:
    def __init__(self,background,character,width=1280,height=720,language='en'):
        self.width,self.height,self.s=width,height,width/960
        self.cfg=THEMES[background]
        background_path=Path(ASSETS)/background/'background.png'
        im=load_image(background_path) if background_path.is_file() else draw_background(background,width,height)
        ratio=max(width/im.width,height/im.height)
        im=im.resize((math.ceil(im.width*ratio),math.ceil(im.height*ratio)),Image.Resampling.LANCZOS)
        x,y=(im.width-width)//2,(im.height-height)//2
        self.bg=im.crop((x,y,x+width,y+height))
        images={}
        for pose in POSES:
            pose_path=Path(ASSETS)/character/(pose+'.png')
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

    def group(self,obj,p,action):
        x,y=obj['x'],obj['y']
        self.text(x+105,y-15,obj['label'],17,max_width=240)
        if obj['count']==0:
            self.text(x+105,y+60,'0',55,self.cfg['color']);return
        if obj['kind'] in ('dime','counter'):
            n=obj['count'];cols=min(10,n)
            available_width=460 if self.object_group_count==1 else 245
            size=48 if n<=5 else 32
            while size>8:
                gap=size+6
                cols=max(1,min(n,int(available_width/gap)))
                if math.ceil(n/cols)*gap<=180:break
                size-=2
            gap=size+6
            cols=max(1,min(n,int(available_width/gap)))
            for i in range(n):
                if action=='count' and i>=max(1,math.ceil(p*n)):
                    color='#e2e7ec'
                else:color='#d9e5ef' if obj['kind']=='dime' else '#eca66f'
                xx=x+(i%cols)*gap;yy=y+12+(i//cols)*gap
                self.rect((xx,yy,xx+size,yy+size),color,size/2,'#71889d')
                if obj['kind']=='dime' and size>=22:self.text(xx+size/2,yy+size/2,'10c',max(10,size*.31),max_width=size-2)
            if obj['kind']=='dime':self.text(x+105,min(409,y+35+math.ceil(n/cols)*gap),f'{n} dimes = {n*10} cents',17,max_width=245)
            return
        cursor=y+10
        h,t,o=obj['parts'];rh,rt,ro=obj.get('removed',[0,0,0])
        for value,n,removed in [(100,h,rh),(10,t,rt),(1,o,ro)]:
            if not n:continue
            cellw,cellh,cols=(52,52,4) if value==100 else ((17,64,12) if value==10 else (18,18,10))
            for i in range(n):
                xx=x+(i%cols)*(cellw+5);yy=cursor+(i//cols)*(cellh+6)
                remove=action=='remove' and p>.2 and i>=n-removed
                color='#dbe1e6' if remove else ('#e6c85d' if value==100 else '#74b9e5' if value==10 else '#f0a16c')
                self.rect((xx,yy,xx+cellw,yy+cellh),color,3,'#547c9b')
                if value==10:
                    for k in range(1,10):self.line([(xx+1,yy+k*cellh/10),(xx+cellw-1,yy+k*cellh/10)],'#5088b4',1)
                elif value==100:
                    for k in range(1,10):
                        self.line([(xx+k*cellw/10,yy),(xx+k*cellw/10,yy+cellh)],'#b39b3d',1)
                        self.line([(xx,yy+k*cellh/10),(xx+cellw,yy+k*cellh/10)],'#b39b3d',1)
                if remove:
                    self.line([(xx,yy),(xx+cellw,yy+cellh)],'#b44f4d',2)
                    self.line([(xx+cellw,yy),(xx,yy+cellh)],'#b44f4d',2)
            cursor+=math.ceil(n/cols)*(cellh+6)+8
        self.text(x+105,min(417,cursor+6),f'Value: {obj["count"]}',17,max_width=240)

    def number_line(self,data,p):
        start,end=data['start'],data['end']
        lo=min(start,end,0)-4;hi=max(start,end,0)+4
        def xx(v):return 377+(v-lo)/(hi-lo)*505
        yy=285
        self.line([(377,yy),(890,yy)],'#54748e',3)
        for v in sorted(set([start,end,0])):
            self.line([(xx(v),yy-8),(xx(v),yy+8)],'#54748e',2)
            self.text(xx(v),yy+27,str(v),24,max_width=75)
        count=data.get('count',0);step=data.get('step',1)
        for i in range(count):
            x0,x1=xx(start-step*i),xx(start-step*(i+1))
            box=(round(min(x0,x1)*self.s),round((yy-40)*self.s),round(max(x0,x1)*self.s),round(yy*self.s))
            self.d.arc(box,start=180,end=360,fill=self.cfg['color'] if i<math.ceil(p*count) else '#cbd5de',width=max(1,round(2*self.s)))
        current=start+(end-start)*ease(p)
        self.rect((xx(current)-7,yy-10,xx(current)+7,yy+4),'#ea9f59',7)
        self.text(630,365,f'{count} jumps of {step}' if count else f'Start at {start}',23,self.cfg['color'])
        if count:self.text(630,397,f'From {start} to {end}',21)

    def frame(self,a,b,scene,progress,global_time=0):
        p=progress;self.im=self.bg.copy()
        pose=self.poses[scene['pose']]
        bob=2*math.sin(global_time*2)
        if scene['kind']=='result':bob-=10*abs(math.sin(p*math.pi*3))
        self.im.alpha_composite(pose,(round(158*self.s-pose.width/2),round((433+bob)*self.s-pose.height)))
        self.layer=Image.new('RGBA',self.im.size);self.d=ImageDraw.Draw(self.layer)
        self.rect((320,27,939,442),(255,253,247,249),25)
        self.rect((338,43,921,94),self.cfg['color'],16)
        self.text(629,69,scene['heading'],23,'white',550,True)
        self.text(629,126,scene['equation'],38,max_width=550)
        action=scene['actions'][0]['type'] if scene['actions'] else 'reveal'
        if scene.get('submitted_answer') is not None and scene['kind']=='intro':
            self.text(629,165,f'Your answer: {scene["submitted_answer"]}',21,'#a86931')
        objects=scene['objects']
        if action in ('merge','remove') and 'after_objects' in scene:
            if p>=.72:objects=scene['after_objects']
        self.object_group_count=len(objects)
        for index,obj in enumerate(objects):
            if action=='exchange' and index>0 and p<.38:
                continue
            drawing=dict(obj)
            if action=='merge' and p<.72:
                drawing['x']=obj['x']+(545-obj['x'])*ease(p/.72)*.2
            self.group(drawing,p,action)
        if action=='exchange' and p>=.38:
            self.text(638,245,'=',32,self.cfg['color'],max_width=35)
        if 'number_line' in scene:self.number_line(scene['number_line'],p)
        if 'illustrations' in scene:
            from .drawing import draw_shapes
            illustrations = Image.new('RGBA', (960, 540))
            draw_shapes(ImageDraw.Draw(illustrations), scene['illustrations'], p)
            artwork = illustrations.crop((60, 110, 900, 375))
            artwork = artwork.resize((round(555*self.s), round(210*self.s)), Image.Resampling.LANCZOS)
            self.layer.alpha_composite(artwork, (round(350*self.s), round(180*self.s)))
        if not objects and 'number_line' not in scene and 'illustrations' not in scene:
            self.text(629,270,'LET US THINK!' if scene['kind']=='intro' else scene['equation'],38,self.cfg['color'])
        if action=='celebrate':
            for i in range(14):
                x=350+(i*79)%550;y=165+(i*29+p*95)%250
                self.rect((x,y,x+4,y+7),['#e6c65e','#71bace','#ee9d86'][i%3],2)
        self.rect((35,458,925,525),(255,253,247,250),18)
        self.text(480,491,scene['caption'],21,max_width=850)
        self.im.alpha_composite(self.layer)
        return self.im.convert('RGB')
