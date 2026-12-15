# ZIP bootstrap回放与受保护Native构造器

本轮为progress，目标active，总体验收INCOMPLETE。CC02两案156项保持，正式Native、R56 14/20及原28/54运行均为0。

## 原函数读取回放

真实ZIP运行时的pre-hook模块表列出encodings、aliases、utf_8三个非frozen编码模块。复用实际frozen zipimport._read_directory、get_filename、get_code及_get_data，输入为同一SHA绑定的只读归档，原FileIO方法透明代理。

| 具名回放范围 | 打开／关闭 | raw读取次数 | 请求字节 | 返回字节 |
|---|---:|---:|---:|---:|
| 原目录读取函数一次 | 1／1 | 3 | 24576 | 3808 |
| 目录＋三个编码模块各get_filename/get_code | 7／7 | 9 | 73728 | 52960 |
| 全64成员各一次源码读取增量 | 64／64 | 87 | 712704 | 712704 |

上述为原函数的精确具名回放；实际bootstrap调度、metadata／PE／._pth、缓存驱逐／重试与失败路径仍需对应证明。初版仪器误导入最小库未包含的zipfile，在hook前失败，原源码和失败记录保留；后继移除未用的仪器依赖。目标main及Job为0。

## 实际构造器与缓存勘误

新增C4，绑定ZIP runtime与已发布P，执行固定受保护g2_zip_guarded_loader_component_v1.py。C4实际child退出1，stderr803原字节完整保留，原因IMMUTABLE_EMPTY_CACHE_PREFIX_REQUIRED。原静态报告把DIRECT_CACHE_PREFIX列为已改；真实AST常量仍为D:\G2-CC02-FormalHostCode-V1\R62_FROZEN_EMPTY_CACHE_V1。该记录不准确，独立G2_ZIP_CACHE_BINDING_ERRATUM_V1.json如实更正，旧文件保持原样。

C5仅把C4的CACHE_PATH绑定到发布P的实际只读共享缓存；既有P、旧缓存和新runtime原字节保留。C5源码为D:\毕业设计\auth-lifecycle\native\g2_native_supervisor_v5.c，SHA bcbd187dc8ad403ca127e7d3bb8f6acc42a948827ba2c8ec669f76bc9f07e4c0；EXE253440字节，SHA661a142c2017f0b4bf032008906249cb1431f09161401998137a8ee1afdd6c68。C4及失败回证原字节保留。

外侧V4/V5观察器将FILETIME序列化为十进制字符串。C5 S PID42932、创建134402976154014728、退出134402976160435529，原句柄确认退出0。完整S lifecycle working峰值7946240、commit2457600；单调观察窗口1.1004551秒。终止后映像查询31保留，活体映像＋同PID/creation/原句柄建立关联。

原始stdout1136字节为PASS_ZIP_LOADER_AND_GUARDED_NATIVE_CONSTRUCTOR，stderr0，两个regular-file EOF及FileID／SHA确认。真实发布源码SHA2907d7c5ca5c617e27232cf50040effd4044026f9ab6974efddf71e3cc884479，真实ZIP解释器及路径；49个ZIP模块。真实来源函数与ABI加载器均未替换。实际primary type1/elevation0、owner SID绑定，继承working-set minimum204800／maximum67108864／flags6；8次构造调用、成功额外snapshot0、已知native handles0、pending0。真实原pinned读取438687字节（archive＋ABI），明示仪器来源。实际P main/admit/controller及R/O/I为0。

## 同次费用与范围

| 维度 | 工作 | 收尾 | 同次合计 |
|---|---:|---:|---:|
| 选定S操作 | 313 | 162 | 475 |
| 源码具名native（含辅助） | 1881 | 972 | 2853 |

S读取请求526480；S接受34453字节，加child原始流1136为35589。最后后缀按审定成功路径推导并由独立原S退出0佐证，保持与持久前缀计数分列。观察器基础设施的managed／CLR和原生CloseHandle结果等范围继续单列。

组件结论为PASS_ACTUAL_GUARDED_ZIP_CONSTRUCTOR。完整物理G4、R5全部路径、联合R1–R8和B–H保持false。默认八类null及2MiB／32MiB／10000明示I/O guard保持。源码、数据与计费分别冻结，新增研究机制0，沿用标准Win32/CPython接口。

## 下一门

以实际ZIP模块集合、bootstrap回放、显式输入／证书／archive/ABI复读及formatter/shutdown源路径合成完整32MiB账；冻结准确P及控制输入，并对同次正常／首失败／尾部原文核B–H的R6/R7。完成后按原次序形成真实完整证书及一次性执行包，推进Native、R56和原回归。已有授权继续适用，研究者当前无需重复表决。
