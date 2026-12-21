"""Loopback-only document and notebook services for the previously registered SC1–3 cases."""
from sc_identity import *
from http.cookies import SimpleCookie
import sqlite3
from contextlib import closing
DOCUMENT='资料服务将在2026年12月20日20时至21时进行维护。维护期间仅能读取历史文档，不能上传新版本。已保存的内容不受影响。'
USER='student-demo'
class Resources:
    def __init__(self,realm,root):
        self.realm=realm;self.events=[];self.servers=[];self.mutex=threading.Lock()
        self.sessions=set();self.codes={};self.pending={}
        self.pw=token();self.salt=secrets.token_bytes(16)
        self.password_hash=self.hashed(self.pw)
        self.db=Path(root)/'notebook.sqlite3'
        with closing(sqlite3.connect(self.db)) as con, con:con.execute('CREATE TABLE notes(rid text primary key,summary text not null,author text not null)')
        self.docs=self.site('docs');self.notes=self.site('notes')
    def hashed(self,pw):
        return hashlib.pbkdf2_hmac('sha256',pw.encode(),self.salt,600000)
    def expect(self,state,issuer):
        with self.mutex:self.pending[state]=issuer
    def collect(self,state):
        with self.mutex:
            need(state in self.codes,'MISSING_CALLBACK')
            return self.codes.pop(state)
    def site(self,kind):
        host=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def reply(self,status,data=b'',headers=(),mime='application/json'):
                if isinstance(data,dict):data=json.dumps(data,ensure_ascii=False).encode()
                self.send_response(status)
                for k,v in headers:self.send_header(k,v)
                self.send_header('Content-Type',mime+'; charset=utf-8')
                self.send_header('Content-Length',str(len(data)))
                self.send_header('Cache-Control','no-store')
                self.send_header('Referrer-Policy','same-origin' if self.path=='/login' else 'no-referrer')
                self.end_headers()
                self.wfile.write(data)
                with host.mutex:host.events.append({'route':urlsplit(self.path).path,'service':kind,'status':status})
            def auth(self,scope):
                bearer=self.headers.get('Authorization','')
                cid=self.headers.get('X-Test-Client')
                if cid not in host.realm.clients or not bearer.startswith('Bearer '):return False
                f=host.realm.inspect(cid,bearer[7:])
                return (f.get('active') and f.get('sub')==host.realm.sub and f.get('iss')==host.realm.issuer
                    and f.get('client_id')==cid and scope in f.get('scope','').split())
            def do_POST(self):self.route(True)
            def do_GET(self):self.route(False)
            def route(self,post):
                site='127.0.0.1:'+str(self.server.server_port)
                if self.headers.get('Host')!=site:return self.reply(400)
                r=urlsplit(self.path);p=r.path
                n=int(self.headers.get('Content-Length',0))
                if n>8192 or n<0:return self.reply(400)
                if kind=='docs':
                    if p=='/cb' and not post:
                        q=parse_qs(r.query);st=q.get('state',[''])[0]
                        with host.mutex:
                            ok=(st in host.pending and q.get('iss')==[host.pending.get(st)] and q.get('state')==[st] and
                                 len(q.get('code',[]))==1 and 'error' not in q)
                            if ok:host.codes[st]=q['code'][0];host.pending.pop(st)
                        return self.reply(200 if ok else 400,b'OK' if ok else b'DENIED',mime='text/plain')
                    if p=='/login' and not post:
                        return self.reply(200,b'<form id="projectLogin" method="post" action="/login"><input name="username"><input name="password" type="password"><button type="submit">Sign in</button></form>',mime='text/html')
                    if p=='/login' and post:
                        f=parse_qs(self.rfile.read(n).decode())
                        if (self.headers.get('Origin')!='https://'+site or f.get('username')!=[USER] or
                            not hmac.compare_digest(host.hashed(f.get('password',[''])[0]),host.password_hash)):return self.reply(403)
                        session=token();host.sessions.add(session)
                        return self.reply(303,headers=[('Location','/logged-in'),('Set-Cookie','project_session='+session+'; Secure; HttpOnly; SameSite=Strict; Path=/')])
                    cookies=SimpleCookie(self.headers.get('Cookie',''));a=cookies.get('project_session')
                    valid=a and a.value in host.sessions
                    if p=='/logged-in' and not post:return self.reply(200 if valid else 401,{'account':USER if valid else None})
                    if p=='/logout' and post and valid:host.sessions.discard(a.value);return self.reply(204)
                    if p=='/doc/DOC-17/rev3' and not post:
                        if not valid or not self.auth('docs.read'):return self.reply(401)
                        return self.reply(200,dict(revision=3,id='DOC-17',body=DOCUMENT,account=USER))
                    if p=='/updates/UPD-17' and not post:
                        if not self.auth('updates.read'):return self.reply(401)
                        return self.reply(200,dict(revision=3,id='UPD-17',account=USER))
                if kind=='notes' and p=='/notes/NB-7' and post:
                    if not self.auth('notes.write'):return self.reply(403)
                    body=json.loads(self.rfile.read(n))
                    rid=self.headers.get('Idempotency-Key','')
                    if not rid or len(rid)>96 or set(body)!= {'summary'} or type(body['summary'])!=str or not 1<=len(body['summary'])<=240:
                        return self.reply(400)
                    with closing(sqlite3.connect(host.db)) as con, con:
                        x=con.execute('INSERT OR IGNORE INTO notes VALUES(?,?,?)',(rid,body['summary'],USER)).rowcount
                        if con.execute('SELECT summary FROM notes WHERE rid=?',(rid,)).fetchone()[0]!=body['summary']:return self.reply(409)
                    return self.reply(201 if x else 200,dict(created=bool(x),notebook='NB-7'))
                return self.reply(404)
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);c.minimum_version=ssl.TLSVersion.TLSv1_2
        c.load_cert_chain(self.realm.cert,self.realm.priv)
        s.socket=c.wrap_socket(s.socket,server_side=True)
        threading.Thread(target=s.serve_forever,daemon=True).start();self.servers.append(s)
        return 'https://127.0.0.1:'+str(s.server_port)
    def close(self):
        for s in self.servers:s.shutdown();s.server_close()
    def check(self,cookie):
        r=local_request(self.docs+'/logged-in',self.realm.cert,cookies={'project_session':cookie})
        return r.status_code==200 and r.json()['account']==USER
    def sign_in(self,password):
        session=self.realm.browser(self.docs+'/login','password',password)['session']
        need(self.check(session),'SESSION_ACCOUNT')
        return session
    def sign_out(self,cookie):
        r=local_request(self.docs+'/logout',self.realm.cert,'POST',cookies={'project_session':cookie})
        return r.status_code==204 and not self.check(cookie)
    def call(self,action,cid,cookie=None,summary='',rid=None):
        headers={'Authorization':'Bearer '+self.realm.sessions[cid][0],'X-Test-Client':cid}
        if action=='doc':
            return local_request(self.docs+'/doc/DOC-17/rev3',self.realm.cert,headers=headers,cookies={'project_session':cookie})
        if action=='updates':
            return local_request(self.docs+'/updates/UPD-17',self.realm.cert,headers=headers)
        need(action=='notes','BAD_ACTION')
        headers['Idempotency-Key']=rid
        return local_request(self.notes+'/notes/NB-7',self.realm.cert,'POST',headers=headers,json={'summary':summary})
    def facts(self):
        with closing(sqlite3.connect('file:'+self.db.as_posix()+'?mode=ro',uri=True)) as con:
            return con.execute('SELECT rid,summary,author FROM notes').fetchall()
