# G2 V458 准备决定与现场入口

## V442 现场证据

在先前已核验的管理员 Windows PowerShell 窗口执行下列整段。脚本自行复核原控制台的创建时间和资格。现场回证会落盘。若已出现槽或结果，保留现场。

```powershell
if ($PID -ne 30756) { throw 'EXISTING_V442_CONSOLE_REQUIRED' }
$path = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V442_PROTECTED_ISSUER_BIRTH_LAB_V1\publish_and_observe_v2.py'
$loader = @'
import sys
from pathlib import Path
from _sha2 import sha256
p = Path(sys.argv[1])
with p.open("rb", buffering=0) as stream:
    source = stream.read(19431)
if len(source) != 19430 or sha256(source).hexdigest() != "34392675b8980ebf19b5fdcda0b40d7e68dc59c0a72faaadf5edcd6a6c5b642d":
    raise RuntimeError("V442_SOURCE_INTEGRITY")
exec(compile(source, str(p), "exec"), {"__name__": "__main__", "__file__": str(p)})
'@
& 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c $loader $path
```

V442 使用具名诊断额度一次，正式 Native 额度单列。若脚本在槽后停止，保留原始回证和双流。

## R47 准备额度决定

129 个文件和 14 个目录使用独占创建及逐件同物回读。拟用准备段上限为 10,000 次工作调用、64 MiB 工作读取和 24 MiB 写入。含旧外层预留的具名账为 9,542 次、64,292,764 字节读取、21,890,310 字节写入及收尾预留。实际耗时与隐式 I/O 待现场核实。

同意时可回复以下两行。范围只覆盖该清单的一次准备。正式回归继续按既有准入。

```text
SHA-256=5b75cd2a743c5ff329196f4ea313c7c7413121fd715696bb74646d6c6f5b2919
G2_R47_V458_PREPARATION_CAPS=APPROVE
```

## R56

V26 的发布器和计划已独立冻结。当前缺合格准备进程的原柄终态和随后普通令牌的同物回读。实际发布结果与后续正式 R56 的启动许可分别登记。
