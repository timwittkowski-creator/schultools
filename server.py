#!/usr/bin/env python3
"""Local classroom server. No database or external service."""
import argparse, io, json, secrets, socket, string, threading, os, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import qrcode
import qrcode.image.svg

PARSER=argparse.ArgumentParser(description='Ticket Studio classroom server')
PARSER.add_argument('--port',type=int,default=int(os.environ.get('PORT','8765')))
PARSER.add_argument('--base-url',help='Override address encoded in the QR code, e.g. http://192.168.1.20:8765')
ARGS=PARSER.parse_args()
try:
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.connect(('192.0.2.1',80)); ip=sock.getsockname()[0]
except OSError: ip='127.0.0.1'
BASE=(ARGS.base_url or os.environ.get('RENDER_EXTERNAL_URL') or f'http://{ip}:{ARGS.port}').rstrip('/')
HTML=Path(__file__).with_name('ticket.html').read_bytes()
HOME=Path(__file__).with_name('index.html').read_bytes()
ANGLE_GAME=Path(__file__).with_name('winkelspiel.html').read_bytes()
FRACTION_GAME=Path(__file__).with_name('bruchlabor.html').read_bytes()
PASSWORD=os.environ.get('TEACHER_PASSWORD','')
TTL=7200
def expire():
    for code in list(ROUNDS):
        if time.monotonic()-ROUNDS[code]['created']>TTL: del ROUNDS[code]
ROUNDS={}; LOCK=threading.RLock()

def public(r): return {k:r[k] for k in ('code','kind','question','open')}
def teacher(r): return {**public(r),'answers':list(r['answers']),'url':BASE+'/s/'+r['code']}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def reply(self,status,data,mime='application/json'):
        if mime=='application/json': data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.end_headers();self.wfile.write(data)
    def fail(self,message,status=400): self.reply(status,{'error':message})
    def do_GET(self):
        u=urlparse(self.path); p=u.path
        if p in ('/','/index.html'): return self.reply(200,HOME,'text/html; charset=utf-8')
        if p=='/winkelspiel.html': return self.reply(200,ANGLE_GAME,'text/html; charset=utf-8')
        if p=='/bruchlabor.html': return self.reply(200,FRACTION_GAME,'text/html; charset=utf-8')
        if p=='/api/status': return self.reply(200,{'live':True})
        if p=='/ticket.html' or p=='/s' or p.startswith('/s/'):
            return self.reply(200,HTML,'text/html; charset=utf-8')
        code=p.rsplit('/',1)[-1].upper()
        with LOCK:
            expire()
            r=ROUNDS.get(code)
            if not r: return self.fail('Runde nicht gefunden.',404)
            if p.startswith('/api/student/'): return self.reply(200,public(r))
            if p.startswith('/api/teacher/'):
                if not secrets.compare_digest(parse_qs(u.query).get('key',[''])[0].encode(),r['key'].encode()): return self.fail('Kein Zugriff.',403)
                return self.reply(200,teacher(r))
            if p.startswith('/qr/'):
                image=qrcode.make(BASE+'/s/'+code,image_factory=qrcode.image.svg.SvgPathImage,box_size=8,border=4); b=io.BytesIO();image.save(b);return self.reply(200,b.getvalue(),'image/svg+xml')
        self.fail('Nicht gefunden.',404)
    def do_POST(self):
        p=urlparse(self.path).path
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192:return self.fail('Ungültige Anfrage.')
            d=json.loads(self.rfile.read(n)); assert isinstance(d,dict)
        except (ValueError,AssertionError):return self.fail('Ungültige Anfrage.')
        with LOCK:
            expire()
            if p=='/api/create':
                if not PASSWORD or not isinstance(d.get('password'),str) or not secrets.compare_digest(d['password'].encode(),PASSWORD.encode()):return self.fail('Lehrkraft-Passwort fehlt oder ist falsch.',403)
                question=d.get('question');kind=d.get('kind')
                if not isinstance(question,str) or not question.strip() or len(question)>300 or kind not in ('Entry-Ticket','Exit-Ticket','Blitzlicht'):return self.fail('Ungültige Frage.')
                if len(ROUNDS)>=100:return self.fail('Zu viele Runden. Server neu starten.')
                while True:
                    code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(6))
                    if code not in ROUNDS:break
                r={'created':time.monotonic(),'code':code,'question':question.strip(),'kind':kind,'open':True,'answers':[],'key':secrets.token_urlsafe(24)};ROUNDS[code]=r
                return self.reply(200,{'round':teacher(r),'key':r['key']})
            code=d.get('code');r=ROUNDS.get(code) if isinstance(code,str) else None
            if not r:return self.fail('Runde nicht gefunden.',404)
            if p=='/api/answer':
                text=d.get('text')
                if not r['open']:return self.fail('Diese Runde wurde beendet.',409)
                if not isinstance(text,str) or not text.strip() or len(text)>400:return self.fail('Bitte eine Antwort mit höchstens 400 Zeichen eingeben.')
                if len(r['answers'])>=300:return self.fail('Antwortlimit erreicht.',409)
                r['answers'].append({'id':secrets.token_hex(8),'text':text.strip()});return self.reply(200,{'ok':True})
            if p=='/api/toggle':
                key=d.get('key')
                if not isinstance(key,str) or not secrets.compare_digest(key.encode(),r['key'].encode()):return self.fail('Kein Zugriff.',403)
                r['open']=not r['open'];return self.reply(200,teacher(r))
        self.fail('Nicht gefunden.',404)
def cleanup():
    while True:
        time.sleep(60)
        with LOCK: expire()
if __name__=='__main__':
    threading.Thread(target=cleanup,daemon=True).start()
    print(f'Lehrkraft: http://localhost:{ARGS.port}\nSchülernetz: {BASE}/s\nBeenden: Strg+C. Alle Tickets werden beim Beenden verworfen.',flush=True)
    ThreadingHTTPServer(('0.0.0.0',ARGS.port),Handler).serve_forever()
