import ast
import math
import re
from fractions import Fraction
from .assets import THEMES, POSES

class StoryboardError(ValueError):
    pass

MAX_SCENES = 24

def grab_text(obj,field='',default=''):
    if obj is None:return default
    if isinstance(obj,str):return obj
    if isinstance(obj,(int,float)):return str(obj)
    if isinstance(obj,dict):
        for k in ('text','value','content','script','speech','line'):
            if k in obj:return grab_text(obj[k],default=default)
    raise StoryboardError(f'{field} must be text or a text-bearing object')

def normalize(raw):
    if not isinstance(raw,dict):raise StoryboardError('Root must be a JSON object')
    candidate=raw.get('storyboard',raw)
    if isinstance(candidate,dict):raw=candidate
    scenes=raw.get('scenes',raw.get('steps'))
    if not isinstance(scenes,list) or not scenes:raise StoryboardError('Provide non-empty scenes[] (or steps[])')
    if len(scenes)>MAX_SCENES:raise StoryboardError('Too many scenes (max 24)')
    output=[]
    for i,s in enumerate(scenes):
        if not isinstance(s,dict):raise StoryboardError(f'Scene {i+1} must be an object')
        visuals=s.get('visuals',{})
        if isinstance(visuals,list):
            objs=visuals
            visuals={}
        elif isinstance(visuals,dict):objs=s.get('objects',visuals.get('objects',[]))
        else:raise StoryboardError(f'Invalid visuals in scene {i+1}')
        if isinstance(objs,dict):objs=[objs]
        if objs is None:objs=[]
        if not isinstance(objs,list):raise StoryboardError('objects must be a list')
        if len(objs)>30:raise StoryboardError('Max 30 object groups per scene')
        normalized=[]
        for obj in objs:
            if not isinstance(obj,dict):raise StoryboardError('Each object must be a dict')
            typ=str(obj.get('type',obj.get('kind',''))).lower().strip()
            aliases={'coins':'coin','dots':'counter','blocks':'counter','items':'counter','rect':'rectangle','fraction_bar':'fraction','number_line':'numberline','triangle_shape':'triangle'}
            typ=aliases.get(typ,typ)
            allowed={'dime','penny','nickel','quarter','coin','counter','circle','square','rectangle','triangle','star','fraction','numberline','text','bar'}
            if typ not in allowed:raise StoryboardError(f'Unsupported object {typ!r}; supply text/shape or implement this object')
            count=obj.get('count',obj.get('quantity',1))
            if type(count)!=int or not 0<=count<=100:raise StoryboardError('Object count must be integer 0..100')
            normalized.append({**obj,'type':typ,'count':count})
        dur=s.get('duration_seconds',s.get('duration',s.get('seconds')))
        if dur is not None:
            try:dur=float(dur)
            except (TypeError,ValueError):raise StoryboardError('duration must be numeric')
            if not 1<=dur<=90:raise StoryboardError('duration must be 1..90s')
        narr=grab_text(s.get('narration',s.get('voiceover',s.get('script',''))),'narration')
        eq=grab_text(s.get('equation',s.get('math_expression',visuals.get('equation',''))),'equation')
        title=grab_text(s.get('title',s.get('heading',raw.get('title','Math Adventure'))),'title')
        caption=grab_text(s.get('caption',s.get('explanation',visuals.get('text',''))),'caption')
        actions=s.get('actions',[])
        if actions is None:actions=[]
        if not isinstance(actions,list):raise StoryboardError('actions must be a list')
        # Explicitly unsupported motions rejected to avoid pretending to execute them.
        supported={'show','appear','fade_in','count','reveal','show_equation','highlight','write','display','hold'}
        for a in actions:
            op=(a if isinstance(a,str) else a.get('type',a.get('action','')) if isinstance(a,dict) else '').strip().lower()
            if op not in supported:raise StoryboardError(f'Unsupported action {op!r} in scene {i+1}; map it explicitly')
        output.append({'title':title[:160],'narration':narr[:1800],'equation':eq[:260], 'caption':caption[:600], 'objects':normalized,'duration':dur,'actions':actions})
    return output

OPS={ast.Add:lambda a,b:a+b,ast.Sub:lambda a,b:a-b,ast.Mult:lambda a,b:a*b,ast.Div:lambda a,b:a/b,ast.FloorDiv:lambda a,b:a//b,ast.UAdd:lambda a:+a,ast.USub:lambda a:-a}
def calculate_expression(expr):
    """Restricted arithmetic only; no eval/exec; exact Fraction results."""
    if len(expr)>100:raise StoryboardError('Expression too long')
    expr=expr.replace('×','*').replace('÷','/').replace('−','-')
    tree=ast.parse(expr,mode='eval')
    def walk(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            if abs(n.value)>1000000:raise StoryboardError('Number outside supported range')
            return Fraction(str(n.value))
        if isinstance(n,ast.UnaryOp) and type(n.op) in OPS:return OPS[type(n.op)](walk(n.operand))
        if isinstance(n,ast.BinOp) and type(n.op) in OPS:
            a,b=walk(n.left),walk(n.right)
            if b==0 and isinstance(n.op,(ast.Div,ast.FloorDiv)):raise StoryboardError('Division by zero')
            return OPS[type(n.op)](a,b)
        raise StoryboardError('Only numeric arithmetic +, -, ×, ÷ and parentheses are supported for automatic solving')
    result=walk(tree.body)
    if abs(result)>1000000:raise StoryboardError('Result outside supported range')
    return result

def from_problem(problem, explanation=None, age=7):
    """For arithmetic, calculate exactly. For other problems require an externally supplied explanation."""
    p=str(problem).strip()
    if not p or len(p)>400:raise StoryboardError('Problem must be 1..400 characters')
    expr=p.split('=')[0].strip() if p.endswith('=') else p
    try:
        result=calculate_expression(expr)
        answer=str(result.numerator) if result.denominator==1 else f'{result.numerator}/{result.denominator}'
        text=explanation or f'Let us solve {p}. The answer is {answer}.'
        return {'title':f'Math Adventure (age {age})','scenes':[
            {'title':'Our Math Problem','caption':p,'narration':f'Let us solve {p} together.'},
            {'title':'Work Through It','equation':f'{p} = {answer}' if not p.endswith('=') else f'{p} {answer}', 'narration':text},
            {'title':'Great Job!','equation':f'Answer: {answer}','narration':f'Our answer is {answer}. Great job!'}]}
    except (StoryboardError,SyntaxError):
        if not explanation:raise StoryboardError('Word, algebraic and other non-arithmetic problems need a verified explanation or complete storyboard from upstream; cannot invent a correct solution.')
        return {'title':f'Math Adventure (age {age})','scenes':[{'title':'Our Math Problem','caption':p,'narration':p},{'title':'Let’s Understand','caption':explanation,'narration':explanation}]}

# Input arithmetic, exact-count storyboard planning, and validation.
SCENE_SECONDS = (4, 5, 6, 6, 5, 4)


def parse_problem(text):
    text = str(text).strip().replace('−', '-').replace('–', '-').replace('＋', '+')
    m = re.fullmatch(r'([0-9]{1,2})\s*([+\-])\s*([0-9]{1,2})', text)
    if not m:
        raise ValueError('Enter two whole numbers from 0 to 99 with + or -, for example 27 + 15 or 42 - 18.')
    a, op, b = int(m[1]), m[2], int(m[3])
    return a, op, b


def parse_inputs(question, answer=''):
    a, op, b = parse_problem(question)
    answer = '' if answer is None else str(answer).strip().replace('−', '-')
    if answer == '':
        submitted = None
    elif re.fullmatch(r'-?[0-9]{1,3}', answer) and -99 <= int(answer) <= 198:
        submitted = int(answer)
    else:
        raise ValueError('Leave Student answer blank, or enter a whole number from -99 to 198.')
    return a, op, b, submitted


def calculate(a, op, b):
    return a + b if op == '+' else a - b


def mode_for(result, submitted):
    return 'teaching' if submitted is None else ('verification' if submitted == result else 'correction')


def blocks(oid, count, label, x=390, y=200, parts=None, removed=None):
    if parts is None:
        parts = [count//100, count%100//10, count%10]
    return dict(id=oid, kind='base_ten', count=count, unit_value=1,
                parts=parts, label=label, x=x, y=y, removed=removed or [0,0,0])


def coins(oid, count, label, x, y):
    return dict(id=oid, kind='dime', count=count, unit_value=10,
                label=label, x=x, y=y)


def make_scene(kind, heading, narration, equation, objects, action='reveal', caption='', **extra):
    return dict(kind=kind, heading=heading, narration=narration,
                compact_narration=narration, equation=equation, objects=objects,
                actions=[dict(type=action)], caption=caption or equation,
                pose='celebrating' if kind=='result' else ('idle' if kind=='intro' else 'pointing'),
                duration=5, **extra)


def plan_math(question, answer='', theme='dino_space'):
    a, op, b, submitted = parse_inputs(question, answer)
    result = calculate(a, op, b)
    mode = mode_for(result, submitted)
    at, ao, bt, bo = a//10, a%10, b//10, b%10
    eq = f'{a} {op} {b} = {result}'
    intro = f'Let us solve {a} '+('plus' if op=='+' else 'minus')+f' {b} together.'
    if mode=='correction':
        intro=f'You answered {submitted}. Let us check and correct it.'
    elif mode=='verification':
        intro=f'Your answer, {submitted}, is correct. Let us verify it.'
    scenes=[make_scene('intro','YOUR MATH MISSION' if mode=='teaching' else 'CHECK YOUR ANSWER',intro,
                       f'{a} {op} {b} = ?',[],caption=THEMES[theme]['mission_en'])]
    if op=='+':
        raw_t, raw_o = at+bt, ao+bo
        carry = raw_o>=10
        final_t, final_o = raw_t+int(carry), raw_o%10
        scenes += [
            make_scene('setup','BUILD BOTH NUMBERS',f'Build {a} and {b} using tens and ones.',f'{a} + {b} = ?',
                       [blocks('a',a,f'First number: {a}',375),blocks('b',b,f'Second number: {b}',675)]),
            make_scene('ones','COMBINE THE ONES',f'{ao} ones plus {bo} ones makes {raw_o} ones.',f'{ao} + {bo} = {raw_o}',
                       [blocks('ones_a',ao,'First ones',395,210,[0,0,ao]),blocks('ones_b',bo,'Second ones',705,210,[0,0,bo])],action='merge',
                       after_objects=[blocks('merged_ones',raw_o,f'{raw_o} ones combined',430,210,[0,0,raw_o])]),
            make_scene('exchange','TRADE TEN ONES' if carry else 'KEEP THE ONES',
                       f'Trade ten ones for one ten. Keep {final_o} ones.' if carry else f'Fewer than ten ones. Keep {final_o} ones.',
                       (f'10 + {final_o} = {raw_o}' if carry else f'0 + {raw_o} = {raw_o}'),
                       [blocks('before_trade',raw_o,'Before the trade',395,205,[0,0,raw_o]),
                        blocks('after_trade',raw_o,'Same value after',700,205,[0,int(carry),final_o])],
                       action='exchange' if carry else 'reveal',caption='One ten equals ten ones.' if carry else 'No trade is needed.'),
            make_scene('tens','COMBINE THE TENS',
                       f'{at} tens plus {bt} tens'+(' plus the new ten' if carry else '')+f' makes {final_t} tens.'+(f' Trade ten tens for one hundred.' if final_t>=10 else ''),
                       f'{at*10} + {bt*10+int(carry)*10} = {final_t*10}',
                       [blocks('all_tens',final_t*10,'Before grouping',375,205,[0,final_t,0]),
                        blocks('grouped_tens',final_t*10,'Same value grouped',675,205,[final_t//10,final_t%10,0])],
                       action='exchange' if final_t>=10 else 'reveal',caption='Ten tens equal one hundred.' if final_t>=10 else f'{final_t} tens and {final_o} ones.')]
    elif result>=0:
        borrow=ao<bo
        work_t,work_o=at-int(borrow),ao+10*int(borrow)
        after_ones=a-bo
        scenes += [
            make_scene('setup','BUILD THE STARTING NUMBER',f'Start with {a}. We will take away {b}.',f'{a} - {b} = ?',
                       [blocks('start',a,f'Start: {a}',450,200)]),
            make_scene('exchange','TRADE ONE TEN' if borrow else 'CHECK THE ONES',
                       f'Trade one ten for ten ones. Now there are {work_o} ones.' if borrow else f'There are enough ones. No trade is needed.',
                       f'{work_t*10} + {work_o} = {a}',
                       [blocks('before',a,'Before the trade',375,200),blocks('after',a,'Same value after',675,200,[0,work_t,work_o])],
                       action='exchange' if borrow else 'reveal',caption='The value stays the same.'),
            make_scene('ones','TAKE AWAY THE ONES',f'{work_o} ones minus {bo} ones leaves {work_o-bo} ones.',f'{work_o} - {bo} = {work_o-bo}',
                       [blocks('remove_ones',a,f'Take away {bo} ones',430,195,[0,work_t,work_o],[0,0,bo])],action='remove',
                       after_objects=[blocks('ones_remaining',after_ones,f'Remaining: {after_ones}',430,195,[0,work_t,work_o-bo])]),
            make_scene('tens','TAKE AWAY THE TENS',f'{work_t} tens minus {bt} tens leaves {work_t-bt} tens.',f'{work_t*10} - {bt*10} = {(work_t-bt)*10}',
                       [blocks('remove_tens',after_ones,f'Take away {bt} tens',430,195,[0,work_t,work_o-bo],[0,bt,0])],action='remove',
                       after_objects=[blocks('remaining',result,f'Remaining: {result}',430,195)])]
    else:
        intermediate=a-bt*10
        scenes += [
            make_scene('setup','START ON THE NUMBER LINE',f'Start at {a} on the number line.',f'{a} - 0 = {a}',[],action='jump',number_line=dict(start=a,end=a)),
            make_scene('tens','MOVE LEFT BY TENS',f'Move left {bt} jumps of ten, from {a} to {intermediate}.',f'{a} - {bt*10} = {intermediate}',[],action='jump',number_line=dict(start=a,end=intermediate,step=10,count=bt)),
            make_scene('ones','MOVE LEFT BY ONES',f'Now move left {bo} single steps to {result}.',f'{intermediate} - {bo} = {result}',[],action='jump',number_line=dict(start=intermediate,end=result,step=1,count=bo)),
            make_scene('negative','UNDERSTAND THE NEGATIVE SIGN',f'The answer is {abs(result)} below zero. We write {result}.',eq,[],action='jump',number_line=dict(start=0,end=result,step=1,count=abs(result)),caption='A negative number is to the left of zero.')]
    if mode=='correction':
        final=f'The correct answer is {result}, not {submitted}. Good checking!'
    elif mode=='verification':
        final=f'{result} is confirmed. You solved it correctly!'
    else:
        final=f'{a} '+('plus' if op=='+' else 'minus')+f' {b} equals {result}. Great work!'
    scenes.append(make_scene('result','CORRECTED ANSWER' if mode=='correction' else 'MISSION COMPLETE',final,eq,
                             [blocks('result',result,f'Total: {result}',450,205)] if result>=0 else [],action='celebrate',
                             caption=f'Submitted: {submitted}    Correct: {result}' if mode=='correction' else eq))
    if mode=='correction':
        # Distinct wording in every scene, without inventing an error cause.
        for scene in scenes[1:-1]:
            scene['narration']='Recheck: '+scene['narration'][0].lower()+scene['narration'][1:]
            scene['heading']='RECHECK '+scene['heading'].removeprefix('CHECK ')
    for i,scene in enumerate(scenes):
        scene['duration']=SCENE_SECONDS[i]
        scene['speech']=scene['narration']
        scene['compact']=scene['narration']
        scene['submitted_answer']=submitted
    plan=dict(schema_version='1.0',title='Two Digit Math Adventure',question=f'{a} {op} {b}',
              a=a,operator=op,b=b,result=result,submitted_answer=submitted,mode=mode,
              duration_target=30,scenes=scenes)
    validate_storyboard(plan)
    return plan


def plan_toby(answer=''):
    a,op,b,submitted=parse_inputs('20 + 30',answer)
    mode=mode_for(50,submitted)
    scenes=[
        make_scene('intro','TOBY HAS TWO DIMES','Toby has two dimes. Each dime is worth ten cents.','10 + 10 = 20',
                   [coins('toby_start',2,'Toby has 2 dimes',470,220)]),
        make_scene('setup','THREE MORE DIMES','His friend gives him three more dimes. That is thirty cents.','10 + 20 = 30',
                   [coins('friend',3,'Friend gives 3 dimes',440,220)]),
        make_scene('merge','BRING THE DIMES TOGETHER','Bring the two dimes and three dimes together.','2 + 3 = 5',
                   [coins('first',2,'2 dimes',390,220),coins('more',3,'3 dimes',700,220)],action='merge',
                   after_objects=[coins('all',5,'5 dimes together',430,220)]),
        make_scene('count','COUNT THE VALUE','Count by tens: ten, twenty, thirty, forty, fifty cents.','20 + 30 = 50',
                   [coins('counted',5,'Each dime is worth 10 cents',430,220)],action='count'),
        make_scene('compare','CHECK THE TOTAL','Five dimes are worth fifty cents.','20 + 30 = 50',
                   [coins('verified',5,'5 dimes = 50 cents',430,220)]),
        make_scene('result','TOBY KNOWS HIS TOTAL','Toby has fifty cents altogether. Great counting!','20 + 30 = 50',
                   [coins('final',5,'50 cents altogether',430,220)],action='celebrate')]
    if submitted is not None:
        scenes[0]['narration']=f'You answered {submitted} cents. Toby starts with two dimes.'
        scenes[4]['narration']=(f'Five dimes make fifty cents, not {submitted}.' if mode=='correction' else 'Your answer of fifty cents is correct.')
        scenes[4]['caption']=f'Submitted: {submitted} cents. Checked: 50 cents.'
    for i,s in enumerate(scenes):
        s.update(duration=SCENE_SECONDS[i],speech=s['narration'],compact=s['narration'],submitted_answer=submitted)
    plan=dict(schema_version='1.0',title="Toby's Dimes",question='20 + 30',a=20,operator='+',b=30,result=50,
              submitted_answer=submitted,mode=mode,duration_target=30,scenes=scenes)
    validate_storyboard(plan)
    return plan


def validate_storyboard(plan):
    if plan.get('schema_version')!='1.0':raise ValueError('Unsupported storyboard schema.')
    a,op,b=parse_problem(plan['question'])
    if (plan.get('a'),plan.get('operator'),plan.get('b'))!=(a,op,b):raise ValueError('Storyboard operands must match its question.')
    if plan['result']!=calculate(a,op,b):raise ValueError('The storyboard result is incorrect.')
    submitted=plan.get('submitted_answer')
    if submitted is not None and (type(submitted)is not int or not -99<=submitted<=198):raise ValueError('Invalid submitted answer.')
    if plan.get('mode')!=mode_for(plan['result'],submitted):raise ValueError('Storyboard mode does not match the submitted answer.')
    scenes=plan.get('scenes',[])
    if not 1<=len(scenes)<=12:raise ValueError('A storyboard must contain 1 to 12 scenes.')
    total=0
    for s in scenes:
        for k in ['kind','narration','equation','objects','actions','heading','pose','caption','duration']:
            if k not in s:raise ValueError(f'Missing scene field: {k}')
        if not isinstance(s['narration'],str) or not s['narration'].strip() or len(s['narration'])>1200:raise ValueError('Invalid narration.')
        if s['pose'] not in POSES:raise ValueError('Unknown character pose.')
        if not isinstance(s['duration'],(int,float)) or not math.isfinite(s['duration']) or s['duration']<=0:raise ValueError('Invalid scene duration.')
        total+=s['duration']
        eq=re.fullmatch(r'(-?\d+)\s*([+\-])\s*(-?\d+)\s*=\s*(-?\d+|\?)',s['equation'])
        if not eq:raise ValueError('Use a numeric addition/subtraction equation, optionally ending in ?.')
        if eq[4]!='?' and calculate(int(eq[1]),eq[2],int(eq[3]))!=int(eq[4]):raise ValueError('Incorrect scene equation.')
        for group in [s['objects'],s.get('after_objects',[])]:
            if len(group)>4:raise ValueError('Too many object groups in one scene.')
            for obj in group:
                if obj['kind'] not in ['base_ten','dime','counter']:raise ValueError('Unsupported object kind.')
                n=obj['count']
                if type(n) is not int or not 0<=n<=198:raise ValueError('Object counts must be whole numbers from 0 to 198.')
                if not (350<=obj['x']<=850 and 170<=obj['y']<=300):raise ValueError('Object anchor outside the teaching area.')
                if obj['kind']=='base_ten':
                    parts=obj['parts'];removed=obj.get('removed',[0,0,0])
                    if len(parts)!=3 or any(type(x)is not int or x<0 for x in parts):raise ValueError('Invalid place values.')
                    if sum(x*v for x,v in zip(parts,[100,10,1]))!=n:raise ValueError('Block value does not equal object count.')
                    if len(removed)!=3 or any(type(r)is not int or not 0<=r<=p for r,p in zip(removed,parts)):raise ValueError('Invalid removed objects.')
                elif obj['kind']=='dime' and obj['unit_value']!=10:raise ValueError('A dime must be worth ten cents.')
        if not isinstance(s['actions'],list) or not s['actions']:raise ValueError('Each scene needs at least one supported action.')
        if s['actions'][0].get('type')=='exchange' and len(s['objects'])==2:
            if s['objects'][0]['count']!=s['objects'][1]['count']:raise ValueError('Exchange before and after values must match.')
        for action in s['actions']:
            if action.get('type') not in ['reveal','merge','exchange','remove','jump','count','celebrate']:raise ValueError('Unsupported action type.')
        if 'after_objects' in s:
            before=sum(o['count']*o.get('unit_value',1) for o in s['objects'])
            after=sum(o['count']*o.get('unit_value',1) for o in s['after_objects'])
            removed=sum(sum(r*v for r,v in zip(o.get('removed',[0,0,0]),[100,10,1])) for o in s['objects'])
            if after!=before-removed:raise ValueError('Object action does not conserve the expected value.')
        if 'number_line' in s:
            line=s['number_line']
            if 'count' in line and line['start']-line['step']*line['count']!=line['end']:raise ValueError('Number-line action is inconsistent.')
    if abs(total-30)>.001:raise ValueError('Initial scene durations must total 30 seconds.')
    return plan
