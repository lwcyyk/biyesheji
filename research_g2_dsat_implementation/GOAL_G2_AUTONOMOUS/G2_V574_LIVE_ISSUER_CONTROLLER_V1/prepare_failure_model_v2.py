from pathlib import Path
HERE=Path(__file__).resolve().parent
directory=HERE/'MODEL_V2'
directory.mkdir()
source=(HERE/'MODEL/failure_model.c').read_text(encoding='utf-8')
source=source.replace('if(!g2_chain_open_meter(1048576,16))return 2;',
                      'ZeroMemory(&C,sizeof(C));if(!g2_chain_open_meter(1048576,16))return 2;')
(directory/'failure_model.c').write_text(source,encoding='utf-8',newline='\n')
check=(HERE/'check_failure_model.py').read_text(encoding='utf-8').replace("target=HERE/'MODEL'", "target=HERE/'MODEL_V2'")
exec(compile(check,str(HERE/'check_failure_model.py'),'exec'),{'__file__':str(HERE/'check_failure_model.py')})
