"""حالة 1: بيع كاش، مرتجع كامل لنفس الفاتورة، وإلغاء سلة قبل الدفع.

بيتأكد إن: البيع بيزوّد التقرير والدرج والمخزون، المرتجع بيرجّعهم مرة واحدة،
وإلغاء السلة مش بيسجّل أي فاتورة.
"""
import os, sys, time, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qa import Q

PID = int(os.environ.get('PID', '8'))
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


def srows():
    s = json.loads(q.db('sales') or '[]')
    t = [x for x in s if str(x.get('day')) == time.strftime('%Y-%m-%d')]
    tot = sum((x.get('total') or 0) for x in t if not x.get('void') and not x.get('ret'))
    ret = sum((x.get('total') or 0) for x in t if not x.get('void') and x.get('ret'))
    return len(t), round(tot, 2), round(ret, 2)


def stock():
    d = json.loads(q.db('products') or '[]')
    p = [x for x in d if x.get('id') == PID]
    return [(x.get('st'), x.get('cost'), (x.get('wh') or {}).get('main')) for x in p]


def boxnum():
    t = q.ev("(function(){var b=document.getElementById('box');return b?b.innerText.replace(/\\s+/g,' ').slice(0,60):'none'})()")
    m = re.search(r'(\d+-\d+)', t.replace('\u2066', '').replace('\u2069', ''))
    return m.group(1) if m else 'FAIL|' + t


print('BASE', fig()[0], flush=True)
print('BASE_DB', srows(), stock(), flush=True)
nav('sell'); time.sleep(0.6)
q.ev("(function(){var b=document.getElementById('cartClr');if(b)b.click();return 1})()"); time.sleep(0.8)
q.ev("(function(){var c=document.querySelector('.card[data-id=\"%d\"]');if(c)c.click();return 1})()" % PID); time.sleep(1.0)
q.ev("(function(){var b=document.querySelector('#pms button[data-m=\"cash\"]');if(b)b.click();return 1})()"); time.sleep(0.6)
q.ev("(function(){var b=document.getElementById('pay');if(b)b.click();return 1})()"); time.sleep(3.2)
SALE = boxnum()
print('SALE_NO', SALE, flush=True)
q.ev("(function(){var c=document.getElementById('rc');if(c)c.click();return 1})()"); time.sleep(0.8)
print('AFTER_SALE', fig()[0], flush=True)
print('SALE_DRW', fig()[1][:320], flush=True)
print('SALE_DB', srows(), stock(), flush=True)
nav('sell'); time.sleep(0.6)
q.ev("(function(){var b=document.getElementById('rtBtn');if(b)b.click();return 1})()"); time.sleep(2.0)
q.ev("(function(){var i=document.getElementById('rfq');if(i){i.value='%s';i.dispatchEvent(new Event('input',{bubbles:true}))}return 1})()" % SALE); time.sleep(1.8)
q.ev("(function(){var r=document.querySelector('#rfl .lkrow');if(r)r.click();return 1})()"); time.sleep(2.0)
q.ev("(function(){var b=document.getElementById('rfAll');if(b)b.click();return 1})()"); time.sleep(1.0)
q.ev("(function(){var b=document.getElementById('rfOk');if(b)b.click();return 1})()"); time.sleep(4.0)
print('AFTER_RET', fig()[0], flush=True)
print('RET_DRW', fig()[1][:320], flush=True)
print('RET_DB', srows(), stock(), flush=True)
before = srows()
nav('sell'); time.sleep(0.6)
q.ev("(function(){var c=document.querySelector('.card[data-id=\"%d\"]');if(c)c.click();return 1})()" % PID); time.sleep(1.0)
q.ev("(function(){var b=document.getElementById('cartClr');if(b)b.click();return 1})()"); time.sleep(1.2)
print('CANCEL_KEPT_ROWS', before == srows(), srows(), flush=True)
print('ERRS', q.errs(), flush=True)
q.close()
