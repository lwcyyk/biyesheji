from pathlib import Path
import time

HERE=Path(__file__).resolve().parent
body=(HERE/'check_cold_driver.py').read_text(encoding='utf-8')
body=body.replace("HERE/'inputs.frozen.json'", "HERE/'inputs.frozen.v2.json'")
body=body.replace("HERE/'observer_driver.frozen.py'", "HERE/'observer_driver.frozen.v2.py'")
body=body.replace("'ack_read_handle':str(reader.value)}", "'ack_read_handle':str(reader.value),"
                  "'shared_deadline':{'--work-until':str(__import__('time').perf_counter_ns()+60_000_000_000),"
                  "'--tail-until':str(__import__('time').perf_counter_ns()+90_000_000_000)}}")
# Use the exact same start for the required shared tail interval.
body=body.replace("'--tail-until':str(__import__('time').perf_counter_ns()+90_000_000_000)}}", 
                  "'--tail-until':'PENDING'}}\ncapsule['shared_deadline']['--tail-until']=str(int(capsule['shared_deadline']['--work-until'])+30_000_000_000)")
body=body.replace('cold_definitions.stdout.raw','cold_definitions.v2.stdout.raw')
body=body.replace('cold_definitions.stderr.raw','cold_definitions.v2.stderr.raw')
body=body.replace('cold_definitions.actual.json','cold_definitions.v2.actual.json')
exec(compile(body,str(HERE/'check_cold_driver.py'),'exec'),{'__file__':str(HERE/'check_cold_driver.py')})
