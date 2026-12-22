import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
from .jobs import ROOT,create,create_episode,folder,read,launch,public_state

class Dashboard(BaseHTTPRequestHandler):
    def reply(self,data,status=200):
        payload=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def dispatch(self,post):
        port=self.server.server_port
        hosts={f'localhost:{port}',f'127.0.0.1:{port}'}
        if self.headers.get('Host') not in hosts: return self.reply({'error':'Loopback host required'},403)
        if post and (self.headers.get('Content-Type')!='application/json' or self.headers.get('Origin','http://'+self.headers['Host'])!='http://'+self.headers['Host']): return self.reply({'error':'Invalid request origin or content type'},403)
        parts=urlsplit(self.path).path.strip('/').split('/')
        if post:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<=size<=(131072 if parts==['episodes'] else 16384): return self.reply({'error':'Request too large'},413)
            data=json.loads(self.rfile.read(size) or b'{}')
        if parts==[''] and not post: return self.file(Path(__file__).with_name('dashboard.html'),'text/html; charset=utf-8')
        if parts==['episodes']:
            if post:
                if not isinstance(data,dict): return self.reply({'error':'Invalid episode'},400)
                d=create_episode(**data)
                launch(d)
                return self.reply({'id':d.name},201)
            examples=Path(__file__).resolve().parent.parent/'episodes'
            return self.reply([read(examples/file) for file in ('next-fifteen.json','brass-bell.json','quiet-bet.json')])
        if parts==['jobs']:
            if post:
                d=create(**data)
                launch(d)
                return self.reply({'id':d.name},201)
            entries=sorted(ROOT.glob('*/state.json'),key=lambda p:p.stat().st_mtime,reverse=True)
            return self.reply([dict(id=p.parent.name,**public_state(p.parent),created=read(p.parent/'request.json')['created']) for p in entries[:50]])
        if len(parts)==3 and parts[0]=='jobs':
            _,key,action=parts
            d=folder(key)
            state=public_state(d)
            if post and action=='cancel':
                (d/'cancel').touch()
                return self.reply({'accepted':True})
            if post and action=='resume':
                (d/'cancel').unlink(missing_ok=True)
                launch(d)
                return self.reply({'accepted':True})
            if not post and action=='video' and (d/'video.mp4').is_file(): return self.file(d/'video.mp4','video/mp4')
            if not post and action=='state': return self.reply(state)
        return self.reply({'error':'Unknown route'},404)

    def file(self,path,mime):
        with path.open('rb') as f:
            self.send_response(200)
            self.send_header('Content-Type',mime)
            self.send_header('Content-Length',str(path.stat().st_size))
            self.end_headers()
            shutil.copyfileobj(f,self.wfile)

    def handle_request(self,post):
        try: self.dispatch(post)
        except FileNotFoundError: self.reply({'error':'Unknown job'},404)
        except (ValueError,TypeError,KeyError) as e: self.reply({'error':str(e)},400)
        except (BrokenPipeError,ConnectionResetError): pass

    def do_GET(self): self.handle_request(False)
    def do_POST(self): self.handle_request(True)

def serve(port):
    print(f'Open http://127.0.0.1:{port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',port),Dashboard).serve_forever()
