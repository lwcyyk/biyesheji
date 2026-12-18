"""Invoke existing PSCD, solely on isolated AES-GCM test records.
The process receives a digest, never vault materials. No network input interface.
"""
from pathlib import Path
import contextlib, hashlib, io, json, os, re, secrets, shutil, sys, tempfile

def read(p):
    return json.loads(p.read_text(encoding="utf8"))

def main():
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    os.umask(0o077)
    req=json.loads(sys.stdin.buffer.read(1024).decode("ascii"))
    profile=req["profile"]
    if profile not in ("P0","P1","P2") or not re.fullmatch(r"[0-9a-f]{128}",req["digest"]):
        raise ValueError("input")
    if os.getuid()==0:raise RuntimeError("requires non-root account")
    src=Path(__file__).resolve().parent
    vendor=src/'vendor'/'mp-spdz-0.4.4'
    if not vendor.is_dir():return dict(status="BACKEND_UNAVAILABLE")
    for file,digest in read(src/"mp_runtime.json").items():
        if hashlib.sha256((vendor/file).read_bytes()).hexdigest()!=digest:
            return dict(status="BACKEND_MISMATCH")
    with tempfile.TemporaryDirectory(prefix="pscd-local-",dir="/tmp") as tmp:
        work=Path(tmp)/"pscd"
        shutil.copytree(src/'pscd',work,ignore=shutil.ignore_patterns('__pycache__','private','compile_cache','vendor'))
        (work/'vendor').mkdir()
        runtime=work/'vendor/mp-spdz-0.4.4'
        shutil.copytree(vendor,runtime,ignore=shutil.ignore_patterns('__pycache__'))
        (runtime/'bin/Linux-adx/mascot-party.x').chmod(0o700)
        root=work/'revisions/pscd'
        os.chdir(root);sys.path.insert(0,str(root))
        from run_protocol import run_cell,public_reply
        from receive_private import export_for_receiver,decode
        # Fixed n=8 public profile in the archived prototype. Four standard, ephemeral
        # AEAD records contain the fingerprint of an owner-approved metadata snapshot.
        raw=bytes.fromhex(req["digest"])
        key=secrets.token_bytes(16); cipher=AESGCM(key)
        records=[]
        for i in range(4):
            nonce=(i+1).to_bytes(12,"big")
            aad=b"PSCD-epoch-0001".ljust(16,b"\0")
            block=raw[16*i:16*i+16]
            enc=cipher.encrypt(nonce,block,aad)
            records.append(dict(nonce=nonce.hex(),aad=aad.hex(),plain=block.hex(),ciphertext=enc[:-16].hex(),tag=enc[-16:].hex()))
        (root/'private').mkdir()
        fixture=dict(kind="SYNTHETIC_TEST_ORACLE_NOT_PRODUCTION_SECRET",key=key.hex(),records=records)
        (root/'private/source_n8.json').write_text(json.dumps(fixture),encoding='utf8')
        out=root/'run'
        case='bad_tag' if req.get("negative") else "scheduled"
        with contextlib.redirect_stdout(io.StringIO()):
            result=run_cell(dict(n=8,profile=profile,repeat=0,case=case,method="pscd",variant="r5"),out,timeout=110)
        if result.get("status")!="PASS":
            failure=result.get('status','ABORT')
            return dict(status=failure if failure in ('TIMEOUT','BACKEND_FAILED','COMPILE_FAILED') else 'ABORT')
        reply=public_reply(out)
        if reply['state']!='COMMITTED' or reply['receipt']['profile']!=profile:
            return dict(status='INVALID_RECEIPT')
        ctx=read(out/'public_context.json')
        transcript=reply['profile_output']
        public=ctx['public_records']
        source_id='aes-'+hashlib.sha256(json.dumps(public,sort_keys=True).encode()).hexdigest()[:20]
        if source_id!=reply['receipt']['source_id'] or len(public)!=4:
            return dict(status='BAD_SOURCE')
        # The existing source owner can compare the synthetic records to its input.
        if not req.get('negative') and any(t[k]!=records[i][k] for i,t in enumerate(public) for k in ('ciphertext','nonce','aad','tag')):
            return dict(status='SOURCE_CHANGED')
        if profile=="P0":
            if transcript['public_status'] is not None:raise ValueError("public status")
            priv=export_for_receiver(out)
            decoded=decode(read(priv/'public_reply.json'),read(priv/'private_receiver_material.json'),read(priv/'public_model.json'))
            match=bool(decoded['accepted'] and not decoded['support'])
        else:
            match=bool(transcript["public_status"] and not any(int(v,16) for v in transcript["field_output"]))
        # Return only an owner-facing summary, not a public P0 transcript.
        return dict(status="COMMITTED",profile=profile,owner_match=match,
                    public_status_hidden=transcript['public_status'] is None,
                    fields=len(transcript['field_output']),source_id=source_id,
                    backend="MP-SPDZ/MASCOT",parties=len(result['attempts']),
                    successful_parties=sum(int(r.get('exit_code')==0) for r in result['attempts']),
                    mode="synthetic_context_only",negative=case=='bad_tag')
if __name__=='__main__':
    try:answer=main()
    except Exception as exc:answer={'status':'ABORT','kind':type(exc).__name__}
    print(json.dumps(answer))
