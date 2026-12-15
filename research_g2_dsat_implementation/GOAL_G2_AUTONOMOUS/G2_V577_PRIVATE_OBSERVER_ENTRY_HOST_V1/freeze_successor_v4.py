from pathlib import Path
HERE=Path(__file__).resolve().parent
body=(HERE/'freeze_successor_v3.py').read_text(encoding='utf-8')
for first,last in (
    ('observer_driver.frozen.v3.py','observer_driver.frozen.v4.py'),
    ('inputs.frozen.v3.json','inputs.frozen.v4.json'),
    ('management_host.frozen.v3.py','management_host.frozen.v4.py'),
    ('package.frozen.v3.json','package.frozen.v4.json'),
    ('run_from_existing_console_v1.ps1','run_from_existing_console_v2.ps1'),
    ('console.capture.frozen.json','console.capture.frozen.v2.json'),
    ('SITE_COMMAND.md','SITE_COMMAND_V2.md'),
    ('g2-v577-fixed-candidate-source-package/3','g2-v577-fixed-candidate-source-package/4')):
    body=body.replace(first,last)
body=body.replace("ps=ps.replace('[Text.Encoding]::ASCII.GetBytes'", 
    "ps=ps.replace('$poll -lt 384','$poll -lt 600').replace('ElapsedMilliseconds -gt 75000','ElapsedMilliseconds -gt 120000')\n"
    "ps=ps.replace('[Text.Encoding]::ASCII.GetBytes'")
exec(compile(body,str(HERE/'freeze_successor_v3.py'),'exec'),{'__file__':str(HERE/'freeze_successor_v3.py')})
