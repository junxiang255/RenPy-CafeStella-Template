from pathlib import Path
import os, json, secrets, hashlib, webbrowser, shutil, time, re, ast, sys, tempfile, subprocess, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from datetime import datetime

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent
g=root/'game'
sdk_file=here/'sdk.txt'
def find_sdk():
    configured=os.environ.get('RENPY_SDK') or (read(sdk_file).strip().strip('"') if sdk_file.is_file() else '')
    candidates=[Path(configured)] if configured else [p for parent in (root.parent,root.parent.parent,Path(root.anchor)) for p in sorted(parent.glob('renpy-8*-sdk'),reverse=True)]
    for p in candidates:
        if (p/'renpy.py').is_file() and (p/'lib/py3-windows-x86_64/python.exe').is_file():return p
    raise ValueError('未找到 Windows Ren’Py 8 SDK。请在 StoryDesk/sdk.txt 第一行填写包含 renpy.py 的 SDK 目录绝对路径，再重试。')
files=[f for f in ['qiu_story.rpy','script.rpy'] if (g/f).is_file()]
if not files:raise SystemExit('请将编辑器解压到模板根目录，与 game 文件夹并列。')
prefix='/'+secrets.token_hex(18)+'/'
lock=threading.Lock()
def read(p):return p.read_text('utf-8-sig')
def digest(b):return hashlib.sha256(b).hexdigest()
def snapshot(name):
    if name not in files:raise ValueError('文件不在可编辑范围内')
    b=(g/name).read_bytes()
    return dict(name=name,sha=digest(b),text=b.decode('utf-8-sig').replace('\r\n','\n'))
def metadata():
    code=read(g/'characters.rpy')
    cast=ast.literal_eval(code.split('define cafe_cast =',1)[1].split('init 10',1)[0].strip())
    bgs=dict(re.findall(r'image bg (\w+)\s*=\s*cafe_bg\("(\d+)"',read(g/'backgrounds.rpy')))
    return dict(cast=cast,people=json.loads(read(g/'stella_stand/catalog.json')),bgs=bgs,files=files,fox=("qiu_story.rpy" in files and (g/"qiu/wuxue.png").is_file()),sky=("qiu_story.rpy" in files and (g/"qiu/sky.webp").is_file()))
def change(data):
    name=data['name']
    old=snapshot(name)
    if old['sha']!=data['sha']:raise ValueError('磁盘上的脚本已更改。请导出当前草稿，刷新后再合并。')
    text=data['text']
    if not text.strip() or '\0' in text:raise ValueError('空脚本或无效内容')
    path=g/name
    raw=path.read_bytes()
    b=(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+text.replace('\n','\r\n' if b'\r\n' in raw else '\n').encode()
    sdk=find_sdk()
    with tempfile.TemporaryDirectory(prefix='storydesk-') as tmp:
        d=Path(tmp)/'preview'
        shutil.copytree(g,d/'game',ignore=shutil.ignore_patterns('saves','cache','*.rpyc','*.rpymc','.vscode'))
        (d/'game'/name).write_bytes(b)
        cmd=[sdk/'lib/py3-windows-x86_64/python.exe',sdk/'renpy.py',d,'lint']
        proc=subprocess.run(cmd,capture_output=True,timeout=90,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        result=(proc.stdout+proc.stderr).decode('utf-8-sig','replace')
        log=here/'last-lint.txt'
        log.write_text(result,'utf8')
        if (d/'errors.txt').exists():raise ValueError(read(d/'errors.txt')[:1700])
        if proc.returncode or re.search(r'(?m)^game/.*?\.rpy:\d+',result):
            raise ValueError(result[:1700] or 'Ren’Py 检查失败')
    if snapshot(name)['sha']!=data['sha']:raise ValueError('检查期间原文件发生变化，本次未写入。')
    if data['op']=='check' or b==raw:return dict(sha=old['sha'],msg='Ren’Py 检查通过，未改动文件')
    folder=here/'backups'
    folder.mkdir(exist_ok=True)
    bak=folder/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+name+'.bak')
    bak.write_bytes(raw)
    with tempfile.NamedTemporaryFile(dir=g,delete=False,suffix='.tmp') as f:
        f.write(b)
    os.replace(f.name,path)
    return dict(sha=digest(b),msg='已保存 · 原稿在 StoryDesk/backups',backup=bak.name)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def sendbody(self,data,mime='application/json',code=200):
        if isinstance(data,dict):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','private, max-age=600' if mime.startswith('image/') else 'no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)
    def valid(self):
        return self.headers.get('Host')==host and self.path.startswith(prefix)
    def do_GET(self):
        if not self.valid():return self.send_error(404)
        p=urlsplit(self.path).path[len(prefix):]
        if p=='meta':return self.sendbody(meta)
        if p in files:return self.sendbody(snapshot(p))
        if p in ('','app.js','style.css'):
            return self.sendbody((here/(p or 'index.html')).read_bytes(),{'':'text/html; charset=utf-8','app.js':'text/javascript; charset=utf-8','style.css':'text/css'}[p])
        if re.fullmatch(r'(?:stella_stand/(?:bg\d+|l\d+_\d+)\.png|qiu/(?:wuxue\.png|sky\.webp))',p) and (g/p).is_file():
            return self.sendbody((g/p).read_bytes(),'image/'+p.split('.')[-1])
        self.send_error(404)
    def do_POST(self):
        if not self.valid() or self.path!=prefix+'write' or self.headers.get('Origin')!='http://'+host or self.headers.get_content_type()!='application/json':return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<3000000:raise ValueError('大小超出限制')
            body=json.loads(self.rfile.read(n))
            if body['op'] not in ('save','check'):raise ValueError('操作无效')
            with lock:result=change(body)
            self.sendbody(result)
        except Exception as e:self.sendbody(dict(error=str(e)),code=400)
if __name__=='__main__':
    meta=metadata()
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    host='127.0.0.1:'+str(server.server_port)
    url='http://'+host+prefix
    print('剧情编辑器已启动，关闭此窗口退出。\n'+url,flush=True)
    if '--test' not in sys.argv:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
