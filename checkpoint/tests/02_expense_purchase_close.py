"""حالة 2: مصروف كاش، فاتورة شراء كاش، وقفل الدرج.

قبل القفل بيطبع المتوقع، وبعد القفل لازم الفرق يكون 0 ج (ومش "-0 ج").
عدّل COUNTED على المبلغ اللي هتكفيه بالدرج؛ لو سايبه فاضي بيتقفل على المتوقع نفسه.
"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qa import Q

PID = int(os.environ.get('PID', '8'))
EXP = float(os.environ.get('EXP', '40'))
PUR = float(os.environ.get('PUR', '25'))
q = Q(int(os.environ.get('PORT', '10023')))
time.sleep(7)
if q.ev("(function(){var l=document.getElementById('jpl');return !!(l&&l.offsetParent)})()"):
    q.login(); time.sleep(7)


def nav(v):
    q.ev("(function(){var b=document.querySelector('nav button[data-v=\"%s\"]');if(b)b.click();return 1})()" % v)
    time.sleep(1.0)


def fig():
    nav('rep'); time.sleep(2.2)
    r = q.ev("(function(){var g=function(i){var e=document.getElementById(i);return e?e.textContent:'-'};return JSON.stringify({rTot:g('rTot'),rCnt:g('rCnt'),rVoid:g('rVoid'),rExp:g('rExp'),rMon:g('rMon')})})()")
    d = q.ev("(function(){var d=document.getElementById('drw');return d?d.innerText.replace(/\\s+/g,' '):'none'})()")
    return r, d


def expected():
    import re
    t = fig()[1]
    m = re.search(r'النقدي المتوقع في الدرج ([\d,\.]+) ج', t)
    return float(m.group(1).replace(',', '')) if m else None


def stock():
    d = json.loads(q.db('products') or '[]')
    p = [x for x in d if x.get('id') == PID]
    return [(x.get('st'), x.get('cost'), (x.get('wh') or {}).get('main')) for x in p]


nav('more'); time.sleep(0.8)
q.ev("(function(){var b=document.getElementById('expBtn');if(b)b.click();return 1})()"); time.sleep(2.2)
q.ev("""(function(){var a=document.getElementById('expAmt');a.value='%s';a.dispatchEvent(new Event('input',{bubbles:true}));
var p=document.getElementById('expPm');if(p){p.value='cash';p.dispatchEvent(new Event('change',{bubbles:true}))}
var b=document.getElementById('expAdd');if(b)b.click();return 1})()""" % EXP); time.sleep(3.0)
print('AFTER_EXP', fig()[0], flush=True)
nav('more'); time.sleep(0.8)
q.ev("(function(){var b=document.getElementById('purBtn');if(b)b.click();return 1})()"); time.sleep(2.2)
q.ev("""(function(){var s=document.getElementById('purSup');for(var i=0;i<s.options.length;i++){if(s.options[i].text.indexOf('مورد التجربة')>=0){s.value=s.options[i].value;break}}
var it=document.getElementById('purItem');for(var j=0;j<it.options.length;j++){if(it.options[j].text.indexOf('بوكس هدايا')>=0){it.value=it.options[j].value;break}}
var qq=document.getElementById('purQ');qq.value='1';qq.dispatchEvent(new Event('input',{bubbles:true}));
var c=document.getElementById('purC');c.value='%s';c.dispatchEvent(new Event('input',{bubbles:true}));
var a=document.getElementById('purAdd');a.click();return 1})()""" % PUR); time.sleep(2.0)
q.ev("(function(){var p=document.getElementById('purPaid');if(p){p.value='%s';p.dispatchEvent(new Event('input',{bubbles:true}))}var m=document.getElementById('purPm');if(m){m.value='cash';m.dispatchEvent(new Event('change',{bubbles:true}))}return 1})()" % PUR); time.sleep(0.6)
q.ev("(function(){var b=document.getElementById('purSave');if(b)b.click();return 1})()"); time.sleep(3.5)
q.ev("(function(){var t=document.querySelector('#pur .ptb[data-t=\"list\"]');if(t)t.click();return 1})()"); time.sleep(2.0)
print('PURLIST', q.ev("(function(){var a=document.getElementById('purArea');return a?a.innerText.replace(/\\s+/g,' ').slice(0,300):'none'})()"), flush=True)
print('AFTER_PUR', fig()[0], flush=True)
print('PUR_DRW', fig()[1][:340], flush=True)
print('PUR_DB', stock(), flush=True)
exp = expected()
counted = os.environ.get('COUNTED', '').strip()
counted = float(counted) if counted else exp
print('COUNTED', counted, 'EXPECTED', exp, flush=True)
nav('rep'); time.sleep(1.8)
q.ev("(function(){var c=document.getElementById('dCash');if(c){c.value='%s';c.dispatchEvent(new Event('input',{bubbles:true}))}var w=document.getElementById('dWal');if(w){w.value='0';w.dispatchEvent(new Event('input',{bubbles:true}))}return 1})()" % counted); time.sleep(0.8)
q.ev("(function(){var b=document.getElementById('dCloseBtn');if(b)b.click();return 1})()"); time.sleep(3.0)
print('CLOSE_DRW', fig()[1][:520], flush=True)
q.ev("(function(){var d=document.getElementById('drw');var all=d.querySelectorAll('.st,.pmx');for(var i=0;i<all.length;i++){if(all[i].innerText.indexOf('الفرق في الدرج')>=0){all[i].scrollIntoView({block:'center'});return 1}}return 0})()"); time.sleep(1.0)
q.shot('/tmp/check2_closed.png')
print('ERRS', q.errs(), flush=True)
q.close()
