"""Freeze a six-object publication package from the verified V590 workspace build."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V575 = BASE / 'G2_V575_CURRENT_BUILD_PROTECTED_PUBLICATION_V1'
V590 = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1'
PUBLISHER = HERE / 'publish_frozen.py'
WRAPPER = HERE / 'publish_from_existing_console.ps1'
CODE = Path(r'D:\G2-CC02-FormalHostCode-V1')
WITNESS = CODE / 'g2_native_publication_v591.exit.json'
OLD_PUBLISHER_SHA = '1c494d701c96718f09d2340e9a5ec7e9f759ebb5de223510ccdb472b4169aaef'
OLD_WRAPPER_SHA = 'eaf2ff49168105515a08f59b7deea11c0a55359328fb9926a2a6302b7b55ee64'
OLD_INPUT_SHA = 'dec65d9204ed16863adb71756c8458d6f416f7aa7978956142c92224a2842639'


def need(ok, label):
    if not ok:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def exact(path, length, digest):
    with Path(path).open('rb', buffering=0) as handle:
        raw = handle.read(length + 1)
    need(len(raw) == length and sha256(raw).hexdigest() == digest, f'FROZEN_INPUT_MISMATCH:{Path(path).name}')
    return raw


def checked(entry):
    return exact(entry['path'], entry['bytes'], entry['sha256'])


def write(path, body):
    with path.open('xb') as handle:
        handle.write(body)
    return ref(path, body)


def document(path, data):
    return write(path, (json.dumps(data, ensure_ascii=True, indent=2) + '\n').encode('ascii'))


def change(text, old, new, count=1):
    need(text.count(old) == count, f'UNEXPECTED_TEMPLATE_COUNT:{old[:96]}')
    return text.replace(old, new)


def make_publisher(entries, inputs):
    raw = exact(V575 / 'publish_frozen_v3.py', 16723, OLD_PUBLISHER_SHA)
    text = raw.decode('utf-8')
    begin = text.index('LEAVES=')
    end = text.index('\n\ndef need', begin)
    leaf_map = {row['role']: Path(row['protected_target']).name for row in entries}
    text = text[:begin] + f'LEAVES={leaf_map!r}\n' + text[end:]
    text = change(text, 'One bounded publication of the five', 'One bounded publication of the six')
    text = change(text, f"INPUT_SHA='{OLD_INPUT_SHA}'", f"INPUT_SHA='{inputs['sha256']}'")
    text = change(text, 'INPUT_SIZE=2591', f"INPUT_SIZE={inputs['bytes']}")
    text = change(text, 'g2_native_publication_v575.exit.json', WITNESS.name)
    text = change(text, 'g2-v575-current-five', 'g2-v591-current-six', 3)
    text = change(text, 'CURRENT_FIVE_ONLY', 'CURRENT_SIX_ONLY', 4)
    text = change(text, "len({row[1]['identity'] for row in sources})==5", "len({row[1]['identity'] for row in sources})==len(LEAVES)", 2)
    text = change(text, "before['intents']==5 and", "before['intents']==len(LEAVES) and")
    text = change(text, "before['returned_creates']==5 and len(before['objects'])==5", "before['returned_creates']==len(LEAVES) and len(before['objects'])==len(LEAVES)")
    text = change(text, "'objects':5})", "'objects':len(LEAVES)})")
    text = change(text, "limits['R4'].update(files=7,directories=0)",
                  "limits['R4'].update(files=len(LEAVES)+2 if sys.argv[1]=='--publish' else 1,directories=0)")
    text = change(text, "    facts=pub.target_facts(api,handle,EXIT_RECORD,ordinary)",
                  "    facts=api.identity(handle,EXIT_RECORD)\n"
                  "    descriptor=api.descriptor(handle)\n"
                  "    allowed=api.allowed_mask(descriptor['raw'],ordinary)\n"
                  "    need(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'] and\n"
                  "         descriptor['sha256']=='d2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8' and\n"
                  "         allowed==1179817 and not allowed&0xD0156,'V591_EXACT_DOTNET_WITNESS_AUTHORITY')")
    text = change(text, "         value['original_terminal'] and value['original_close_returned'] and",
                  "         value['wrapper_source_sha256']==sys.argv[2] and int(value['child_pid'])>0 and\n"
                  "         int(value['child_exited'])>=int(value['child_created'])>0 and\n"
                  "         value['original_terminal'] is True and value['original_close_returned'] is True and")
    text = change(text, "    source=owned_read(api,Path(__file__),32768)",
                  "    source=owned_read(api,Path(__file__),32768)\n"
                  "    wrapper=owned_read(api,HERE/'publish_from_existing_console.ps1',32768)\n"
                  "    need(sha256(wrapper).hexdigest()==sys.argv[2],'V591_READER_WRAPPER_PIN')")
    text = change(text, "        need(sys.argv[1:] in (['--publish'],['--independent-readback'],['--ordinary-preflight']),'V575_MODE')",
                  "        need(sys.argv[1:] in (['--publish'],['--ordinary-preflight']) or\n"
                  "             (len(sys.argv)==3 and sys.argv[1]=='--independent-readback' and len(sys.argv[2])==64 and\n"
                  "              all(c in '0123456789abcdef' for c in sys.argv[2])),'V591_MODE')")
    text = text.replace('V575_', 'V591_').replace('g2-v575-', 'g2-v591-')
    tree = ast.parse(text, filename=str(PUBLISHER))
    compile(tree, str(PUBLISHER), 'exec')
    original_tree = ast.parse(raw)
    names = {'owned_read', 'raw_record', 'retain_if_unknown'}
    for name in names:
        old = next(node for node in original_tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
        new = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
        need(ast.dump(old).replace('V575_', 'V591_') == ast.dump(new), f'OWNERSHIP_FUNCTION_DELTA:{name}')
    return write(PUBLISHER, text.encode('utf-8'))


def make_wrapper(publisher, inputs):
    text = exact(V575 / 'publish_from_existing_console_v5.ps1', 13561, OLD_WRAPPER_SHA).decode('utf-8')
    text = change(text, str(V575), str(HERE))
    text = change(text, 'publish_frozen_v3.py', PUBLISHER.name)
    text = change(text, 'g2_native_publication_v575.exit.json', WITNESS.name)
    text = change(text, OLD_PUBLISHER_SHA, publisher['sha256'], 3)
    text = change(text, OLD_INPUT_SHA, inputs['sha256'], 2)
    text = change(text, 'f.read(16724)', f"f.read({publisher['bytes']+1})")
    text = change(text, 'len(b)==16723', f"len(b)=={publisher['bytes']}")
    text = change(text, 'PASS_PUBLICATION_CURRENT_FIVE_ONLY', 'PASS_PUBLICATION_CURRENT_SIX_ONLY')
    text = change(text, "$bytes=[Text.Encoding]::ASCII.GetBytes(($witness|ConvertTo-Json -Compress))",
                  "$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($witness|ConvertTo-Json -Compress))")
    # Reuse the existing checked interop type, including its name. The new
    # global variables hold only this publication's separate custody objects.
    text = text.replace('V575_', 'V591_').replace('G2V575Publication', 'G2V591Publication').replace('g2-v575-', 'g2-v591-')
    return write(WRAPPER, text.encode('utf-8'))


def main():
    acceptance = json.loads((BASE / 'G2_V590_PARTIAL_ACCEPTANCE_V1.json').read_bytes())
    staged = json.loads(checked(acceptance['staged_publication_manifest']))
    need(staged['state'] == 'PASS_STATIC_NEW_CHAIN_COMPILED_PUBLICATION_NOT_ISSUED' and
         len(staged['objects']) == 6 and not WITNESS.exists(), 'V590_PUBLICATION_SCOPE')
    entries = []
    for item in staged['objects']:
        source = item['staging_source']
        target = Path(item['proposed_leaf'])
        need(target.parent == CODE and not target.exists() and item['mode_proposed'] == 'CREATE_NEW', 'V590_TARGET_SCOPE')
        checked(source)
        entries.append({'role': item['role'], 'frozen_source': source, 'protected_target': str(target),
                        'desired_disposition': 'CREATE_NEW_ONLY'})
    need(len({row['protected_target'] for row in entries}) == 6, 'V590_DISTINCT_TARGETS')
    body_bytes = sum(row['frozen_source']['bytes'] for row in entries)
    inputs = document(HERE / 'inputs.json', {'schema': 'g2-v591-current-six-publication/1', 'entries': entries,
        'body_bytes': body_bytes, 'formal_native_starts': 0, 'automatic_retries': 0, 'create_new_per_leaf': 1})
    publisher = make_publisher(entries, inputs)
    interop = exact(V575 / 'PublicationInterop.dll', 4096,
                    'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735')
    interop_ref = write(HERE / 'PublicationInterop.dll', interop)
    wrapper = make_wrapper(publisher, inputs)
    old_runbook = (V575 / 'SITE_COMMAND_V5.md').read_text(encoding='utf-8')
    cmd = re.search(r'```powershell\n(.+?)\n```', old_runbook, re.DOTALL).group(1)
    cmd = change(cmd, str(V575 / 'publish_from_existing_console_v5.ps1'), str(WRAPPER))
    cmd = change(cmd, '13561', str(wrapper['bytes'])) if cmd.count('13561') == 1 else cmd.replace('13561', str(wrapper['bytes']))
    cmd = change(cmd, OLD_WRAPPER_SHA, wrapper['sha256'], 2).replace('V575_', 'V591_')
    need(re.findall(r'(?<!\d)13561(?!\d)', cmd) == [], 'WRAPPER_LENGTH_ANCHOR')
    site = ('在原 PID 30756 管理员控制台执行下列冻结命令一次，回传最后一行。该入口仅发布六件候选及其独立退出回证。\n\n'
            '```powershell\n' + cmd + '\n```\n')
    site_ref = write(HERE / 'SITE_COMMAND.md', site.encode('utf-8'))
    result = {'schema': 'g2-v591-protected-publication-package/1', 'state': 'FROZEN_PREPARATION_ONLY',
              'original_V590_recipe': acceptance['staged_publication_manifest'],
              'publisher': publisher, 'inputs': inputs, 'wrapper': wrapper, 'interop': interop_ref,
              'site_command': site_ref, 'protected_exit_witness': str(WITNESS), 'protected_code_files': 6,
              'protected_creates_max': 7, 'publisher_file_creates_max': 8, 'publisher_body_write_bytes': body_bytes,
              'source_target_body_read_floor': 3 * body_bytes, 'automatic_retries': 0,
              'publisher_call_caps': {'work': 1024, 'tail': 256, 'work_read_bytes': 5 << 20, 'tail_read_bytes': 512 << 10},
              'outcome_receipt_encoding': 'UTF8_STRICT', 'readback_cli': ['--independent-readback', wrapper['sha256']],
              'publisher_starts_actual': 0, 'formal_native_starts': 0, 'verification_role_starts': 0,
              'protected_creates_actual': 0, 'formal_qualification': False}
    document(HERE / 'package.frozen.json', result)
    print(json.dumps({'state': result['state'], 'publisher': publisher, 'wrapper': wrapper, 'source_target_body_read_floor': 3*body_bytes}))


if __name__ == '__main__':
    main()
