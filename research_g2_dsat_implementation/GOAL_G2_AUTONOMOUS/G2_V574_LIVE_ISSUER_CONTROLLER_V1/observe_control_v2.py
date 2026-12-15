"""Successor observer: terminal identity uses the retained original's times.

The V1 normal attempt stays UNKNOWN_NO_RETRY. This file only runs the distinct
already frozen refusal input; no normal-input retry is provided.
"""
import ctypes as ct
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
source=HERE/'observe_control.py'
module=types.ModuleType('_v574_observer_predecessor')
module.__file__=str(source)
sys.modules[module.__name__]=module
exec(compile(source.read_bytes(),str(source),'exec'),module.__dict__)
live_fingerprint=module.fingerprint
fingerprints=0

def original_fingerprint(meter,handle):
    global fingerprints
    fingerprints+=1
    if fingerprints==1:return live_fingerprint(meter,handle)
    times=[module.wt.FILETIME() for _ in range(4)]
    module.require(meter.call('GetProcessTimes',module.kernel.GetProcessTimes,
                              handle,*map(ct.byref,times)),'OBSERVER_TERMINAL_TIMES')
    return {'pid':meter.call('GetProcessId',module.kernel.GetProcessId,handle),
            'created':str(module.ft(times[0])),'exited':str(module.ft(times[1])),
            'wait':meter.call('WaitForSingleObject',module.kernel.WaitForSingleObject,handle,0),
            'image_basis':'same retained original; image checked live before ACK'}

module.fingerprint=original_fingerprint
if __name__=='__main__':
    module.require(sys.argv[1:]==['refusal'],'DISTINCT_REFUSAL_INPUT_ONLY')
    raise SystemExit(module.main('refusal'))
