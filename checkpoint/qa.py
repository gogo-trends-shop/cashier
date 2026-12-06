import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import B

URL = os.environ.get('TEST_URL', 'http://127.0.0.1:8765/index.html')
EMAIL = os.environ.get('TEST_EMAIL', '')
PASS = os.environ.get('TEST_PASS', '')
HOOK = ("window.confirm=function(){return true};window.prompt=function(){return 'x'};"
        "window.alert=function(){};window.__E=[];"
        "window.addEventListener('error',function(e){window.__E.push(String(e.message))});")


class Q:
    """غلاف صغير حول Chrome headless: تنقّل، تقييم JS، سكرين شوت، وقراءة IndexedDB."""
    def __init__(s, port=9900, url=URL):
        s.b = B(390, 844, True, port, 'about:blank')
        s.b.c('Page.addScriptToEvaluateOnNewDocument', source=HOOK)
        s.b.c('Page.navigate', url=url)
        time.sleep(5)

    def ev(s, js):
        return s.b.ev(js)

    def login(s):
        if not EMAIL or not PASS:
            raise SystemExit('TEST_EMAIL / TEST_PASS مش في البيئة')
        s.ev("(function(){var t=[].find.call(document.querySelectorAll('#jpl .t button'),function(x){return x.dataset.t==='m'});if(t)t.click();"
             "var n=document.getElementById('jn'),p=document.getElementById('jp');"
             "if(n)n.value='%s';if(p)p.value='%s';"
             "var g=document.getElementById('jg');if(g)g.click();return 1})()" % (EMAIL, PASS))
        time.sleep(10)

    def shot(s, p):
        s.b.shot(p)

    def errs(s):
        return s.ev("JSON.stringify(window.__E||[])")

    def db(s, store='products'):
        return s.ev("""(function(){return new Promise(function(res){var r=indexedDB.open(window.DBN);r.onsuccess=function(){var d=r.result;if(!d.objectStoreNames.contains('%s')){res('nostore');return}var t=d.transaction('%s').objectStore('%s').getAll();t.onsuccess=function(){res(JSON.stringify(t.result))};t.onerror=function(){res('qerr')}};setTimeout(function(){res('timeout')},6000)})})()""" % (store, store, store))

    def ls(s, key):
        return s.ev("(function(){try{return localStorage.getItem('%s')}catch(e){return null}})()" % key)

    def close(s):
        s.b.close()
