"""Fetch an exact public OCI image to a lab-only archive, preserving all upstream bytes."""
import concurrent.futures
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import shutil
import sys
import tarfile
import urllib.parse
import urllib.request

IMAGES = {
    'bao': ('openbao/openbao', '01bdba095690b1fe7cc1ec956ca422cfe01fd9a994ea28d9a6a2f84886dc9569',
            'dcl-m606-openbao:2.4.4'),
    'gateway': ('nginx/nginx-unprivileged', '209331cfcaec00da781f5b8a38e0d1c0abd00cb2b51e6ad385a30abbbdb04e15',
                'dcl-m606-nginx:1.28-alpine'),
}

name = sys.argv[1]
repo, digest, image = IMAGES[name]
reg = 'https://ghcr.io'
prefix = reg + '/v2/' + repo
layout = Path('registry') / name
blobs = layout / 'blobs/sha256'
blobs.mkdir(parents=True, exist_ok=True)
token_path = reg + '/token?' + urllib.parse.urlencode({'service': 'ghcr.io', 'scope': 'repository:' + repo + ':pull'})
def wsl_curl(url, headers=(), output=None, resume=False):
    args = ['wsl','-d','Ubuntu-24.04','--exec','curl','-fsSL','--proto','=https',
            '--proto-redir','=https','--max-time','235' if resume else '45']
    for header in headers:
        args += ['-H',header]
    if output is not None:
        target=output.resolve()
        assert target.drive.upper() == 'D:' and target.exists() == resume
        if resume:
            args += ['--continue-at','-']
        args += ['--output','/mnt/d/'+target.as_posix()[3:]]
    args.append(url)
    return subprocess.run(args,capture_output=True,timeout=245 if resume else 55)

token_response = wsl_curl(token_path)
assert token_response.returncode == 0, 'WSL public registry token unavailable'
token_json=token_response.stdout.replace(b'\x00',b'')
start=token_json.find(b'{')
assert start >= 0, 'No JSON token record in WSL reply'
token=json.JSONDecoder().raw_decode(token_json[start:].decode('utf-8','replace'))[0]['token']
authorized=['Authorization: Bearer ' + token]
raw_path=layout/'official-manifest.json'
if not raw_path.exists():
    raw_result = wsl_curl(prefix+'/manifests/sha256:'+digest,
        authorized+['Accept: application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'],
        raw_path)
    if raw_result.returncode:
        raise SystemExit('WSL official raw manifest unavailable for ' + name)
raw_manifest=raw_path.read_bytes()
assert sha256(raw_manifest).hexdigest() == digest
manifest = json.loads(raw_manifest)

def verify(path, desc):
    h = sha256()
    count = 0
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
            count += len(chunk)
    assert count == desc['size'] and 'sha256:' + h.hexdigest() == desc['digest']

def fetch(desc):
    algorithm, hex_digest = desc['digest'].split(':')
    assert algorithm == 'sha256' and len(hex_digest) == 64 and int(hex_digest, 16) >= 0
    assert 0 < desc['size'] < 160 * 1024 * 1024
    target = blobs / hex_digest
    if target.exists():
        verify(target, desc)
        return desc
    partials=sorted((x for x in blobs.glob(hex_digest+'.part-file-*')
                    if 0 < x.stat().st_size < desc['size']),
                    key=lambda x:x.stat().st_size, reverse=True)
    if partials:
        partial = blobs / (hex_digest + '.part-resume')
        assert not partial.exists()
        shutil.copyfile(partials[0],partial)
        resumed=wsl_curl(prefix+'/blobs/'+desc['digest'],authorized,partial,resume=True)
        if resumed.returncode:
            raise RuntimeError('Bounded Range transfer failed with code '+str(resumed.returncode)+' after '+str(partial.stat().st_size)+' bytes for '+name)
        verify(partial,desc)
        partial.rename(target)
        return desc
    for attempt in (1, 2):
        partial = blobs / (hex_digest + '.part-file-' + str(attempt))
        try:
            fetched=wsl_curl(prefix+'/blobs/'+desc['digest'],authorized,partial)
            if fetched.returncode:
                raise RuntimeError('WSL registry transfer failed')
            verify(partial, desc)
            partial.rename(target)
            return desc
        except Exception:
            if attempt == 2:
                raise RuntimeError('Profile ' + name + ' failed fetching an official blob of size ' + str(desc['size'])) from None

descriptors = [manifest['config'], *manifest['layers']]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    checked = list(pool.map(fetch, descriptors))
manifest_path = blobs / digest
if manifest_path.exists():
    assert manifest_path.read_bytes() == raw_manifest
else:
    manifest_path.write_bytes(raw_manifest)
(layout / 'oci-layout').write_text('{"imageLayoutVersion":"1.0.0"}\n', encoding='ascii')
index = {'schemaVersion': 2, 'manifests': [{'mediaType': manifest['mediaType'],
    'digest': 'sha256:' + digest, 'size': len(raw_manifest),
    'platform': {'architecture': 'amd64', 'os': 'linux'},
    'annotations': {'org.opencontainers.image.ref.name': image}}]}
(layout / 'index.json').write_text(json.dumps(index), encoding='ascii')
archive = layout.with_suffix('.tar')
if not archive.exists():
    with tarfile.open(archive, 'x') as tar:
        tar.add(layout / 'index.json', arcname='index.json')
        tar.add(layout / 'oci-layout', arcname='oci-layout')
        tar.add(manifest_path, arcname=manifest_path.relative_to(layout).as_posix())
        for desc in checked:
            path = blobs / desc['digest'].split(':')[1]
            tar.add(path, arcname=path.relative_to(layout).as_posix())
load = subprocess.run(['docker','image','load','--input',str(archive)],capture_output=True,timeout=90)
print(load.stdout.decode('utf-8','replace'))
if load.returncode:
    raise SystemExit('Docker OCI import failed for ' + name + ' with code ' + str(load.returncode))
inspect = subprocess.run(['docker','image','inspect',image,'--format','{{.Id}}'],check=True,capture_output=True,timeout=10)
image_id = inspect.stdout.decode().strip()
assert image_id in (manifest['config']['digest'],'sha256:'+digest)
summary = {
    'source': reg+'/'+repo+'@sha256:'+digest, 'local_reference': image,
    'registry_manifest_sha256': digest, 'loaded_image_id': image_id,'registry_config_digest':manifest['config']['digest'],
    'verified_upstream_blob_count': len(checked), 'raw_archive':archive.as_posix()
}
with Path('evidence/oci-'+name+'.json').open('x',encoding='utf-8') as out:
    json.dump(summary,out,indent=2)
    out.write('\n')
print(json.dumps(summary))
