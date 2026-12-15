"""Recognize the existing Windows TrustedInstaller namespace owner, read only."""
from pathlib import Path
import ast
import sys
import types

HERE=Path(__file__).resolve().parent
source=(HERE/'read_system_python_source.py').read_text(encoding='utf-8')
source=source.replace("('S-1-5-18','S-1-5-32-544')", "('S-1-5-18','S-1-5-32-544',"
                      "'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')")
source=source.replace("pub.need(sd['owner'] in", "result['last_observed_parent']={'path':str(path),'owner':sd['owner'],"
                      "'protected':sd['protected'],'ordinary_maximum':access}\n            pub.need(sd['owner'] in",1)
source=source.replace('system_python_source.actual.json','system_python_source.v2.actual.json')
ast.parse(source)
with (HERE/'read_system_python_source_v2.py').open('x',encoding='utf-8',newline='\n') as out:out.write(source)
module=types.ModuleType('_v574_system_source_v2');module.__file__=str(HERE/'read_system_python_source_v2.py')
sys.modules[module.__name__]=module
exec(compile(source,module.__file__,'exec'),module.__dict__)
