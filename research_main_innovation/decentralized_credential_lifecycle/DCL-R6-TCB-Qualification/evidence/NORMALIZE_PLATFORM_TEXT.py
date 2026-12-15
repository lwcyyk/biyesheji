"""Normalize already saved command text; raw bytes and query count stay fixed."""
from pathlib import Path
import ctypes
from INITIALIZE_REVIEW import E, read, save

data=read(E/'READ_ONLY_PLATFORM_RESULTS.json')
for row in data['records']:
    for stream in ('stdout','stderr'):
        raw=Path(row[stream+'_raw']).read_bytes()
        if raw.startswith(b'\xff\xfe'):
            text=raw.decode('utf-16');codec='UTF-16 BOM'
        elif row['id'].startswith(('H03','H04','H05','H06')) and b'\0' in raw:
            text=raw.decode('utf-16-le');codec='UTF-16LE'
        else:
            try:text=raw.decode('utf-8-sig');codec='UTF-8'
            except UnicodeDecodeError:
                text=raw.decode('oem');codec='Windows OEM '+str(ctypes.windll.kernel32.GetOEMCP())
        row[stream+'_text']=text;row[stream+'_text_encoding']=codec
who=data['records'][0]['stdout_text'].strip()
for row in data['records']:
    if 'token_identity_raw' in row['identity']:row['identity']['token_identity_raw']=who
data['identity']['token_identity_raw']=who
save('READ_ONLY_PLATFORM_RESULTS.json',data)
for name in ('HOST_WSL_REGISTRATION.json','HOST_TARGET_PATHS.json','HOST_FILESYSTEM_METADATA.json'):
    doc=read(E/name)
    def update(value):
        if isinstance(value,dict):
            if 'token_identity_raw' in value:value['token_identity_raw']=who
            for item in value.values():update(item)
        elif isinstance(value,list):
            for item in value:update(item)
    update(doc)
    save(name,doc)
save('PLATFORM_COLLECTION_NOTES.json',{'collector_exit':'All8 commands and native API/registry evidence were saved before a console-only GBK UnicodeEncodeError in the final print.',
    'repair':'Presentation decoding normalized from unchanged raw bytes using UTF-16/UTF-8/Windows OEM. Collector future console output uses ASCII escapes.',
    'commands_reexecuted_for_repair':0,'raw_files_changed':0,'Linux_exec':0,'boot_or_configuration_changes':0})
print({'normalized_existing_records':len(data['records']),'queries_reexecuted':0})
