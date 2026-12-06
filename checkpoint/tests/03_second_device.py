"""حالة 3: جهاز تاني (بروفايل جديد) بعد المزامنة وإعادة التحميل — لازم يشوف نفس أرقام التقرير والدرج والفواتير.

PORT=10025 TEST_PASS=... python3 03_second_device.py
"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from qa import Q

PASS = os.environ.get('TEST_PASS', '')
q = Q(int(os.environ.get('PORT', '10025')))
time.sleep(8)
if q.ev("(function(){var l=document.getElementById('jpl');return !!(l&&l.offsetParent)})()"):
    q.login(); time.sleep(8)


def more():
    q.ev("(function(){var b=document.querySelector('nav button[data-v=\"more\"]');if(b)b.click();return 1})()"); time.sleep(1.2)


more()
if q.ev("(function(){return !!document.getElementById('syOn')})()"):
    q.ev("(function(){var b=document.getElementById('syOn');if(b)b.click();return 1})()"); time.sleep(2.0)
    q.ev("(function(){var i=document.getElementById('syC');if(i){i.value='%s';i.dispatchEvent(new Event('input',{bubbles:true}))}var b=document.getElementById('syGo');if(b)b.click();return 1})()" % PASS); time.sleep(10)
more()
q.ev("(function(){var b=document.getElementById('syNow');if(b)b.click();return 1})()"); time.sleep(20)
q.b.c('Page.reload'); time.sleep(12)
more()
print('BAN', q.ev("(function(){var s=document.getElementById('syS');return s?s.innerText.replace(/\\s+/g,' ').slice(0,90):'-'})()"), flush=True)
q.ev("(function(){var b=document.querySelector('nav button[data-v=\"rep\"]');if(b)b.click();return 1})()"); time.sleep(2.5)
print('REP', q.ev("(function(){var g=function(i){var e=document.getElementById(i);return e?e.textContent:'-'};return JSON.stringify({rTot:g('rTot'),rCnt:g('rCnt'),rVoid:g('rVoid'),rExp:g('rExp'),rMon:g('rMon')})})()"), flush=True)
print('DRW', q.ev("(function(){var d=document.getElementById('drw');return d?d.innerText.replace(/\\s+/g,' ').slice(0,500):'none'})()"), flush=True)
q.ev("(function(){var p=document.getElementById('repPg');if(p)p.scrollTop=0;return 1})()"); time.sleep(0.8)
q.shot('/tmp/check3_dev2_report.png')
q.ev("(function(){var b=document.getElementById('ivBtn');if(b)b.click();return 1})()"); time.sleep(2.5)
print('IV', q.ev("(function(){var a=document.getElementById('ivCnt'),b=document.getElementById('ivSum');return (a?a.textContent:'-')+' | '+(b?b.textContent:'-')})()"), flush=True)
more()
q.ev("(function(){var b=document.getElementById('purBtn');if(b)b.click();return 1})()"); time.sleep(2.5)
q.ev("(function(){var t=document.querySelector('#pur .ptb[data-t=\"list\"]');if(t)t.click();return 1})()"); time.sleep(2.0)
print('PURLIST', q.ev("(function(){var a=document.getElementById('purArea');return a?a.innerText.replace(/\\s+/g,' ').slice(0,340):'none'})()"), flush=True)
s = json.loads(q.db('sales') or '[]')
t = [x for x in s if str(x.get('day')) == time.strftime('%Y-%m-%d')]
print('DBTODAY', len(t), round(sum((x.get('total') or 0) for x in t if not x.get('void') and not x.get('ret')), 2), round(sum((x.get('total') or 0) for x in t if not x.get('void') and x.get('ret')), 2), flush=True)
print('ERRS', q.errs(), flush=True)
q.close()
