from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
root=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'root'
bound=base/'G2_ROOT_KIND_WIDTH_AUDIT_COMPONENT_V1'
cfg=json.loads((bound/'result.json').read_bytes())


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


src=(root/'root_v31_candidate.c').read_text(encoding='utf8')
src=once(src,'static DWORD root_entry_parent_access,root_entry_job_access;',
         'static DWORD root_entry_parent_access,root_entry_job_access;\n'
         'static BOOL root_image_capture_failed,root_failed_metadata_known;\n'
         'static DWORD root_failed_image_index,root_failed_path_state;')
src=once(src,'+sizeof(root_parent_image_extent))',
         '+sizeof(root_parent_image_extent)+sizeof(root_image_capture_failed)+sizeof(root_failed_metadata_known)'
         '+sizeof(root_failed_image_index)+sizeof(root_failed_path_state))')
marker='/* Metadata only. Provider body hash/custody remains a separate G4 gate. */'
helper=r'''
static BOOL root_path_width_profile(const wchar_t *path);
static BOOL root_capture_path_admit(Pin *image,DWORD n)
{
 size_t observed;
 if(!image||C.image_count>=16)return fail("ROOT_CAPTURE_PATH_SCOPE",0);
 observed=wcsnlen(image->path,PATH_CAP);
 if(!n||n>=PATH_CAP||observed!=n||!root_path_width_profile(image->path)){
  root_image_capture_failed=TRUE;root_failed_image_index=(DWORD)C.image_count;
  root_failed_path_state=!n?0U:(n>=PATH_CAP||observed!=n)?2U:1U;root_failed_metadata_known=FALSE;
  return fail(n&&n<PATH_CAP&&observed==n?"ROOT_PROVIDER_IMAGE_PATH_WIDTH":"ROOT_IMAGE_PATH",C.last_error);
 }
 return TRUE;
}
'''
src=once(src,marker,helper+'\n'+marker)
src=once(src,' HMODULE modules[16];DWORD needed=0,i;C.image_count=0;',
         ' HMODULE modules[16];DWORD needed=0,i;C.image_count=0;root_image_capture_failed=FALSE;root_failed_metadata_known=FALSE;')
src=once(src,'  if(!n||n>=PATH_CAP)return fail("ROOT_IMAGE_PATH",C.last_error);',
         '  if(!root_capture_path_admit(image,n))return FALSE;')
src=once(src,'  if(!file||!file_identity(file,image->path,&image->identity,FALSE)||!close_held(file))return FALSE;',
         '''  if(!file||!file_identity(file,image->path,&image->identity,FALSE)){
   root_image_capture_failed=TRUE;root_failed_image_index=(DWORD)C.image_count;root_failed_path_state=1;root_failed_metadata_known=FALSE;return FALSE;}
  if(!close_held(file)){
   root_image_capture_failed=TRUE;root_failed_image_index=(DWORD)C.image_count;root_failed_path_state=1;root_failed_metadata_known=TRUE;return FALSE;}''')
needle=' appendf("]");\n appendf(",\\\"emergency_custody_tariff\\\":'
assert src.count(needle)==1
insert=r''' appendf("],\"ROOT_image_capture_failure\":");
 if(!root_image_capture_failed)appendf("null");
 else {Pin *p=&C.images[root_failed_image_index];
  appendf("{\"path_status\":\"%s\",\"path\":",root_failed_path_state==0?"UNAVAILABLE":root_failed_path_state==2?"TRUNCATED_OR_UNKNOWN":"OBSERVED");
  if(root_failed_path_state==0)appendf("null");else wide_json(p->path);
  if(root_failed_metadata_known){identity_text(p->identity.id,id);appendf(",\"metadata_known\":true,\"bytes\":%llu,\"identity\":\"%s\",\"links\":%lu,\"attributes\":%lu",
    (unsigned long long)p->identity.bytes,id,p->identity.links,p->identity.attributes);}
  else appendf(",\"metadata_known\":false,\"bytes\":null,\"identity\":null,\"links\":null,\"attributes\":null");
  {char raw[PATH_CAP*sizeof(wchar_t)*2+1];hex((const BYTE*)p->path,sizeof(p->path),raw);
   appendf(",\"path_buffer_utf16le_hex\":\"%s\"}",raw);}
 }
 appendf(",\"emergency_custody_tariff\":'''
# Match the literal tail without altering its existing fields.
src=src.replace(needle,insert,1)
for name in ('core_root_pending_diagnostic.c','root_pending_custody_v2.h','root_inherited_vector_v1.h',
             'g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h'):
    fresh(r/name,(root/name).read_bytes())
candidate=r/'root_capture_bound_diagnostic.c';fresh(candidate,src.encode())

fixture=(bound/'report_bound_kind33.c').read_text(encoding='utf8')
fixture=once(fixture,'#include "root_v31_candidate.c"','#include "root_capture_bound_diagnostic.c"')
fixture=once(fixture,' fill_renderer_inputs(3,deferred);',
             ''' fill_renderer_inputs(3,deferred);
 root_image_capture_failed=TRUE;root_failed_metadata_known=TRUE;root_failed_image_index=16;root_failed_path_state=2;
 fill_path_width(C.images[16].path,TRUE);C.images[16].identity.bytes=INT64_MAX;
 memset(C.images[16].identity.id,255,sizeof(C.images[16].identity.id));
 C.images[16].identity.links=C.images[16].identity.attributes=UINT32_MAX;''')
source=r/'report_failure_bound.c';fresh(source,fixture.encode())
exe=r/'report_failure_bound.exe';obj=r/'report_failure_bound.obj'
args=[x.replace(str(bound/'report_bound_kind33.c'),str(source))
        .replace(str(bound/'report_kind33.obj'),str(obj)).replace(str(bound/'report_kind33.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(r))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
if p.returncode==0:
    q=subprocess.run([str(exe)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    fresh(r/'stdout.raw',q.stdout);fresh(r/'stderr.raw',q.stderr)
    res.update({'exit':q.returncode,'rows':[json.loads(x) for x in q.stdout.splitlines()]})
fresh(r/'result.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace')[-1500:]);print(p.stderr.decode(errors='replace'))
