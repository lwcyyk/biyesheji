import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT.parent/'core'/'src'))
sys.path.append(str(ROOT.parents[1]/'研究'/'算法机制重构与原创性验证_2026-11-03'/'.deps'))
