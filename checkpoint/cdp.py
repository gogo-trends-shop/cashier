import json,subprocess,time,urllib.request,base64,websocket,sys
class B:
    def __init__(s,w=390,h=844,mobile=True,port=9222,url='http://localhost:8765/index.html'):
        s.p=subprocess.Popen(['google-chrome','--headless=new','--no-sandbox','--remote-allow-origins=*','--disable-gpu',f'--remote-debugging-port={port}','--user-data-dir=/tmp/cprof%d'%port,'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(50):
            try: t=json.load(urllib.request.urlopen(f'http://localhost:{port}/json'));break
            except: time.sleep(.2)
        t=[x for x in t if x['type']=='page'][0]
        s.ws=websocket.create_connection(t['webSocketDebuggerUrl'],max_size=None,timeout=45);s.i=0
        s.c('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=2,mobile=mobile)
        s.c('Page.enable');s.c('Runtime.enable')
        s.c('Page.navigate',url=url);time.sleep(1.5)
    def c(s,m,**p):
        s.i+=1;s.ws.send(json.dumps({'id':s.i,'method':m,'params':p}))
        while True:
            r=json.loads(s.ws.recv())
            if r.get('id')==s.i: return r.get('result',r)
    def ev(s,js):
        r=s.c('Runtime.evaluate',expression=js,returnByValue=True,awaitPromise=True)
        if 'exceptionDetails' in r: print('JSERR',r['exceptionDetails'].get('exception',{}).get('description'))
        return r.get('result',{}).get('value')
    def shot(s,path):
        s.c('Page.bringToFront')
        d=s.c('Page.captureScreenshot',format='png',fromSurface=True)['data'];open(path,'wb').write(base64.b64decode(d))
    def close(s): s.p.terminate()
