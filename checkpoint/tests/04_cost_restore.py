"""حالة 4 (قبول): اشتري بـ20، اشتري بـ30، الغي الـ20 بس.

المطلوب: التكلفة تفضل 30، المخزون والدرج يتعكسوا مرة واحدة، ونفس النتيجة بعد إعادة التحميل على جهاز تاني.
بيشتغل على صنف واحد (PID، افتراضي 8) ومورد واحد (مورد التجربة).

C1=20 C2=30 python3 04_cost_restore.py
"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qa import Q

PID = int(os.environ.get('PID', '8'))
C1 = os.environ.get('C1', '20')
C2 = os.environ.get('C2', '30')
REASON = os.environ.get('REASON', 'إلغاء الشراء القديم')
q = Q(int(os.environ.get('PORT', '10023')))
time.sleep(7)
if q.ev("(function(){var l=document.getElementById('jpl');return !!(l&&l.offsetParent)})()"):
    q.login(); time.sleep(7)


def cost():
    d = json.loads(q.db('products') or '[]')
    p = [x for x in d if x.get('id') == PID]
    return (p[0].get('cost'), p[0].get('st'), (p[0].get('wh') or {}).get('main')) if p else None


def more():
    q.ev("(function(){var b=document.querySelector('nav button[data-v=\"more\"]');if(b)b.click();return 1})()"); time.sleep(1.0)


def purtab(t):
    q.ev("(function(){var b=document.querySelector('#pur .ptb[data-t=\"%s\"]');if(b)b.click();return 1})()" % t); time.sleep(1.4)


def drawer():
    q.ev("(function(){var b=document.querySelector('nav button[data-v=\"rep\"]');if(b)b.click();return 1})()"); time.sleep(2.0)
    return q.ev("(function(){var d=document.getElementById('drw');return d?d.innerText.replace(/\\s+/g,' ').slice(0,300):'none'})()")


def buy(c):
    more()
    q.ev("(function(){var b=document.getElementById('purBtn');if(b)b.click();return 1})()"); time.sleep(1.6); purtab('new')
    q.ev("""(function(){var s=document.getElementById('purSup');for(var i=0;i<s.options.length;i++){if(s.options[i].text.indexOf('مورد التجربة')>=0){s.value=s.options[i].value;break}}
var it=document.getElementById('purItem');for(var j=0;j<it.options.length;j++){if(it.options[j].text.indexOf('بوكس هدايا')>=0){it.value=it.options[j].value;break}}
var qq=document.getElementById('purQ');qq.value='1';qq.dispatchEvent(new Event('input',{bubbles:true}));
var cc=document.getElementById('purC');cc.value='%s';cc.dispatchEvent(new Event('input',{bubbles:true}));
document.getElementById('purAdd').click();return 1})()""" % c); time.sleep(1.6)
    q.ev("(function(){var p=document.getElementById('purPaid');if(p){p.value='%s';p.dispatchEvent(new Event('input',{bubbles:true}))}return 1})()" % c); time.sleep(0.4)
    q.ev("(function(){var b=document.getElementById('purSave');if(b)b.click();return 1})()"); time.sleep(3.0)
    purtab('list')


print('START', cost(), flush=True)
buy(C1)
print('AFTER_%s' % C1, cost(), flush=True)
buy(C2)
print('AFTER_%s' % C2, cost(), flush=True)
print('DRAWER_BEFORE', drawer(), flush=True)
more()
q.ev("(function(){var b=document.getElementById('purBtn');if(b)b.click();return 1})()"); time.sleep(1.6); purtab('list')
r = q.ev("(function(){var rows=document.querySelectorAll('#purArea tr');for(var i=0;i<rows.length;i++){var t=rows[i].innerText.replace(/\\s+/g,' ');if(t.indexOf(' %s ')>0&&t.indexOf('ملغاة')<0){var b=rows[i].querySelector('.purv');if(b){b.click();return t.slice(0,44)}}}return 'nf'})()" % C1)
time.sleep(1.6)
print('PICK', r, flush=True)
q.ev("(function(){var i=document.getElementById('pvR');if(i){i.value='%s';i.dispatchEvent(new Event('input',{bubbles:true}))}var g=document.getElementById('pvGo');if(g)g.click();return 1})()" % REASON); time.sleep(3.2)
print('COST_AFTER_VOID', cost(), flush=True)
purtab('list')
print('LIST', q.ev("(function(){var a=document.getElementById('purArea');return a?a.innerText.replace(/\\s+/g,' ').slice(0,240):'none'})()"), flush=True)
print('DRAWER_AFTER', drawer(), flush=True)
print('ERRS', q.errs(), flush=True)
q.close()
