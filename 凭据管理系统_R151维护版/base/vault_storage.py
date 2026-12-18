"""Envelope encryption for local lab vaults, using the standard cryptography APIs."""
import json,base64,copy,secrets,hmac
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
PREFIX=b'LCVAULT2'
def encode(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode()
def pack(key,msg,context):
    nonce=secrets.token_bytes(12)
    return nonce+AESGCM(key).encrypt(nonce,msg,context)
def unpack(key,raw,context):return AESGCM(key).decrypt(raw[:12],raw[12:],context)
def derive(pw,salt):
    if not isinstance(pw,str) or not 1<=len(pw)<=512:raise ValueError('请填写主密码')
    return Scrypt(salt=salt,length=32,n=2**17,r=8,p=1).derive(pw.encode())
class Keys:
    def __init__(self,root,wrapped):
        self.root=root; self.wrapped=wrapped
    def use(self,label):
        return HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=PREFIX+b'/'+label).derive(self.root)
def new_keys(wrapping,salt):
    root=secrets.token_bytes(32)
    return Keys(root,pack(wrapping,root,PREFIX+salt))
def bind(i,row,v,salt):
    return encode(['LCVAULT2',salt.hex(),i,row['site'],row['account'],row['kind'],v['n'],v['write']]+([row['clientId']] if row.get('clientId') else []))
def seal(data,key,salt):
    obj=copy.deepcopy(data)
    for i,row in obj['items'].items():
        for v in row['versions']:
            plain=v.pop('value')
            context=bind(i,row,v,salt)
            v['encrypted_value']=base64.b64encode(pack(key.use(b'entry/'+context),plain.encode(),context)).decode()
    obj['audit_mac']=hmac.digest(key.use(b'audit'),encode(obj['history']),'sha256').hex()
    hdr=PREFIX+salt+key.wrapped
    return hdr+pack(key.use(b'snapshot'),encode(obj),hdr)
def opened(raw,key,salt):
    if raw[:84]!=PREFIX+salt+key.wrapped:raise InvalidTag()
    obj=json.loads(unpack(key.use(b'snapshot'),raw[84:],raw[:84]))
    if not hmac.compare_digest(obj.pop('audit_mac'),hmac.digest(key.use(b'audit'),encode(obj['history']),'sha256').hex()):raise InvalidTag()
    for i,row in obj['items'].items():
        if row['id']!=i:raise InvalidTag()
        for v in row['versions']:
            context=bind(i,row,v,salt)
            v['value']=unpack(key.use(b'entry/'+context),base64.b64decode(v.pop('encrypted_value'),validate=True),context).decode()
    return obj
def confirm(key,salt,password):
    try:
        return hmac.compare_digest(key.root,unpack(derive(password,salt),key.wrapped,PREFIX+salt))
    except (ValueError,InvalidTag):return False
def unseal(raw,pw):
    if len(raw)<52 or raw[:8] not in (b'LCVAULT1',PREFIX):raise ValueError('备份格式不受支持')
    salt=raw[8:24];wrap=derive(pw,salt)
    try:
        if raw[:8]==b'LCVAULT1':
            return json.loads(unpack(wrap,raw[24:],raw[:24])),new_keys(wrap,salt),salt
        key=Keys(unpack(wrap,raw[24:84],raw[:24]),raw[24:84])
        return opened(raw,key,salt),key,salt
    except (InvalidTag,ValueError,TypeError,KeyError):raise ValueError('主密码不正确，或文件完整性校验失败')
