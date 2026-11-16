import math
from .storyboard import StoryboardError, grab_text
from .renderer import get_font as font

W = 960

def wrap(draw,text,f,max_width):
    result=[]
    for paragraph in str(text).split('\n'):
        words=paragraph.split();line=''
        for word in words:
            candidate=(line+' '+word).strip()
            if draw.textbbox((0,0),candidate,font=f)[2] <= max_width or not line:line=candidate
            else:result.append(line);line=word
        if line:result.append(line)
    return result

def centered(draw,text,y,size=30,color='#254c7a',limit=850,max_lines=2,bold=False):
    f=font(size,bold)
    lines=wrap(draw,text,f,limit)
    for line in lines[:max_lines]:
        bbox=draw.textbbox((0,0),line,font=f)
        draw.text(((W-(bbox[2]-bbox[0]))/2,y),line,font=f,fill=color)
        y+=int(size*1.32)
    return y

def draw_numberline(d,obj,x0=95,x1=865,y=252):
    low=obj.get('min',0);high=obj.get('max',10)
    if not all(isinstance(x,(int,float)) for x in (low,high)) or low>=high or high-low>40:raise StoryboardError('numberline min/max must be ordered and range <=40')
    d.line((x0,y,x1,y),fill='#347dba',width=5)
    ticks=max(1,min(20,int(high-low)))
    for i in range(ticks+1):
        xx=x0+(x1-x0)*i/ticks
        d.line((xx,y-12,xx,y+12),fill='#347dba',width=3)
        label=f'{low+(high-low)*i/ticks:g}'
        d.text((xx-10,y+19),label,font=font(17),fill='#234d78')
    mark=obj.get('highlight',obj.get('point'))
    if isinstance(mark,(int,float)) and low<=mark<=high:
        xx=x0+(x1-x0)*(mark-low)/(high-low)
        d.ellipse((xx-11,y-25,xx+11,y-3),fill='#f6aa4c')

def draw_fraction(d,obj,x=480,y=246):
    numerator=obj.get('numerator');denominator=obj.get('denominator')
    if not isinstance(numerator,int) or not isinstance(denominator,int) or not 0<=numerator<=denominator<=24 or denominator<1:
        raise StoryboardError('Fraction requires integer numerator/denominator, 0 <= numerator <= denominator <= 24')
    cols=min(denominator,12);rows=math.ceil(denominator/cols)
    unit=min(55,int(680/cols),int(160/rows))
    left=x-cols*unit/2;top=y-rows*unit/2
    for idx in range(denominator):
        r,c=divmod(idx,cols)
        d.rectangle((left+c*unit,top+r*unit,left+(c+1)*unit-3,top+(r+1)*unit-3),fill='#76bdb2' if idx<numerator else '#e5eef7',outline='#3a6888',width=2)
    centered(d,f'{numerator}/{denominator}',top+rows*unit+12,27,max_lines=1)

def draw_shapes(d,objects,progress):
    groups=[]
    for obj in objects:
        typ=obj['type'];n=obj['count']
        if typ=='numberline':draw_numberline(d,obj);continue
        if typ=='fraction':draw_fraction(d,obj);continue
        if typ=='text':centered(d,grab_text(obj.get('text',obj.get('label','')),default=''),215,25,max_lines=3);continue
        groups.extend([(typ,obj)]*n)
    if len(groups)>100:raise StoryboardError('Too many objects to display')
    shown=min(len(groups),math.ceil(progress*len(groups)))
    if shown<=0:return
    cols=min(10,len(groups));rows=math.ceil(len(groups)/cols)
    spacing_x=min(76,770/max(cols,1));spacing_y=min(73,200/max(rows,1));radius=max(9,min(29,spacing_x*.37,spacing_y*.39))
    coins={'dime':('10¢','#f2d7a5'),'nickel':('5¢','#d8e4ef'),'quarter':('25¢','#d8e4ef'),'penny':('1¢','#dfb28c'),'coin':('¢','#f2d7a5')}
    for idx,(typ,obj) in enumerate(groups[:shown]):
        r,c=divmod(idx,cols);width_this=min(cols,len(groups)-r*cols)
        x=W/2+(c-(width_this-1)/2)*spacing_x;y=230+(r-(rows-1)/2)*spacing_y
        box=(x-radius,y-radius,x+radius,y+radius)
        if typ in coins:
            label,col=coins[typ];d.ellipse(box,fill=col,outline='#9a7a50',width=3)
            f=font(max(10,int(radius*.68)),True);bbox=d.textbbox((0,0),label,font=f)
            d.text((x-(bbox[2]-bbox[0])/2,y-(bbox[3]-bbox[1])/2-2),label,font=f,fill='#57462e')
        elif typ in ('circle','counter'):d.ellipse(box,fill='#a9e0cb',outline='#388570',width=3)
        elif typ in ('square','rectangle','bar'):
            d.rectangle(box,fill='#acd9f1',outline='#397dab',width=3)
        elif typ=='triangle':
            d.polygon([(x,y-radius),(x-radius,y+radius),(x+radius,y+radius)],fill='#f8c7a0');d.line([(x,y-radius),(x-radius,y+radius),(x+radius,y+radius),(x,y-radius)],fill='#b87749',width=3)
        elif typ=='star':
            pts=[]
            for k in range(10):
                angle=-math.pi/2+k*math.pi/5;rr=radius if k%2==0 else radius*.45
                pts.append((x+rr*math.cos(angle),y+rr*math.sin(angle)))
            d.polygon(pts,fill='#f3d56f')
