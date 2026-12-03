"""Ready-to-render K-2 math lesson builders with exact arithmetic and structured visual scenes.
Unsupported open-ended word questions require a supplied verified answer/explanation.
"""
from fractions import Fraction
from .storyboard import calculate_expression, StoryboardError, plan_math, plan_toby
import re

def _scene(title,narration,objects=None,equation='',caption='',duration=3.0):
    return dict(title=title,narration=narration,objects=objects or [],equation=equation,caption=caption,duration=duration)

def _frac_text(f):
    return str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'

def arithmetic(expression,age=7):
    result=calculate_expression(expression)
    if age not in range(5,10):raise StoryboardError('Choose an age from 5 to 9')
    exp=expression.replace('*','×').replace('/','÷')
    return {'topic':'arithmetic','age':age,'scenes':[
      _scene('Let’s Solve It',f'Let us solve {exp}!',caption=exp),
      _scene('Step by Step',f'{exp} equals {_frac_text(result)}.',equation=f'{exp} = {_frac_text(result)}'),
      _scene('You Did It!',f'The answer is {_frac_text(result)}. Great job!',equation=f'Answer: {_frac_text(result)}')
    ],'verified_result':_frac_text(result)}

def fraction(numerator,denominator,age=7):
    if not (isinstance(numerator,int) and isinstance(denominator,int) and 0<=numerator<=denominator<=24 and denominator>0):raise StoryboardError('Fraction should be between 0 and 1 with denominator 1..24')
    return {'topic':'fraction','age':age,'scenes':[
      _scene('A Fraction',f'We split one whole into {denominator} equal parts.',objects=[{'type':'fraction','numerator':0,'denominator':denominator}]),
      _scene('Color the Parts',f'We color {numerator} of the {denominator} parts.',objects=[{'type':'fraction','numerator':numerator,'denominator':denominator}],equation=f'{numerator}/{denominator}'),
      _scene('Fraction Fun',f'This shows {numerator} out of {denominator} equal parts.',objects=[{'type':'fraction','numerator':numerator,'denominator':denominator}])
    ]}

def coins(coins_by_type,age=7):
    values={'penny':1,'nickel':5,'dime':10,'quarter':25}
    if not coins_by_type or any(t not in values or type(q)!=int or q<0 for t,q in coins_by_type.items()):raise StoryboardError('Coin types: penny/nickel/dime/quarter; nonnegative integer counts')
    if sum(coins_by_type.values())>50:raise StoryboardError('Max 50 coins')
    total=sum(values[t]*q for t,q in coins_by_type.items())
    objects=[{'type':k,'count':v} for k,v in coins_by_type.items() if v]
    details=', '.join(f'{v} {k}' for k,v in coins_by_type.items() if v)
    return {'topic':'coins','age':age,'scenes':[
       _scene('Counting Coins',f'Let us count {details}.',objects=objects),
       _scene('Add the Values',f'Together these coins make {total} cents.',objects=objects,equation=f'Total = {total}¢'),
       _scene('Amazing!',f'Our answer is {total} cents.',equation=f'{total}¢')
    ],'verified_total_cents':total}

def numberline(start,end,point,age=7):
    if not all(isinstance(v,(int,float)) for v in (start,end,point)) or start>=end or end-start>40 or not start<=point<=end:raise StoryboardError('Require start <= point <= end and number line span <= 40')
    obj=[{'type':'numberline','min':start,'max':end,'highlight':point}]
    return {'topic':'numberline','age':age,'scenes':[
        _scene('Explore the Number Line',f'Here is a number line from {start} to {end}.',objects=obj),
        _scene('Find the Number',f'Look for {point}. The orange dot marks it.',objects=obj,equation=f'Point = {point}')
    ]}

def geometry(shape,count,age=7):
    shape=shape.lower().strip()
    if shape not in {'circle','square','rectangle','triangle','star'} or type(count)!=int or not 1<=count<=40:raise StoryboardError('Shape: circle, square, rectangle, triangle, star; count 1..40')
    obj=[{'type':shape,'count':count}]
    return {'topic':'geometry','age':age,'scenes':[
        _scene('Spot the Shapes',f'Can you find all the {shape}s?',objects=obj),
        _scene('Count Together',f'There are {count} {shape}s.',objects=obj,equation=f'{count} {shape}s'),
        _scene('Great Counting!',f'We counted {count} {shape}s correctly.',objects=obj)
    ],'verified_count':count}

def word_problem(question,verified_answer,verified_explanation,age=7,objects=None):
    if not question or not verified_explanation or verified_answer is None:raise StoryboardError('A word problem requires question, verified_answer, and verified_explanation')
    if len(question)>500 or len(verified_explanation)>1400:raise StoryboardError('Text too long')
    return {'topic':'word_problem','age':age,'scenes':[
        _scene('Math Story',question,caption=question,duration=4),
        _scene('Think It Through',verified_explanation,objects=objects or [],caption=verified_explanation,duration=5),
        _scene('Our Answer',f'The answer is {verified_answer}.',equation=f'Answer: {verified_answer}')
    ],'verified_answer':str(verified_answer)}

def fraction_arithmetic(expression,age=7):
    result=calculate_expression(expression)
    # This handles exact simple rational expressions, and shows an illustrative fraction block for first input term.
    match=re.match(r'^\s*(\d+)\s*/\s*(\d+)',expression)
    first=Fraction(int(match.group(1)),int(match.group(2))) if match else None
    if first is None or not (0<=first<=1 and first.denominator<=24):return arithmetic(expression,age)
    obj=[{'type':'fraction','numerator':first.numerator,'denominator':first.denominator}]
    answer=_frac_text(result)
    return {'topic':'fraction_arithmetic','age':age,'scenes':[
      _scene('Fraction Math',f'Let us solve {expression}.',objects=obj,equation=expression),
      _scene('Calculate Exactly',f'The answer is {answer}.',equation=f'{expression} = {answer}'),
      _scene('Fantastic!',f'We found the exact answer, {answer}.',equation=f'Answer: {answer}')
    ],'verified_result':answer}

EXAMPLES={
 'addition':lambda:arithmetic('12+7'),
 'subtraction':lambda:arithmetic('15-6'),
 'multiplication':lambda:arithmetic('3*4'),
 'division':lambda:arithmetic('12/3'),
 'fraction':lambda:fraction(3,4),
 'fraction_calculation':lambda:fraction_arithmetic('3/4 + 1/4'),
 'coins':lambda:coins({'dime':3,'nickel':1}),
 'numberline':lambda:numberline(0,10,7),
 'geometry':lambda:geometry('triangle',5),
 'word_problem':lambda:word_problem('Mia has 4 apples. She gets 3 more. How many apples does she have?',7,'Four plus three equals seven. Mia has seven apples.',objects=[{'type':'counter','count':7}]),
}
