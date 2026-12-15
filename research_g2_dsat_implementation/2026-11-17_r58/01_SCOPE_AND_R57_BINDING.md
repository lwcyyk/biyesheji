# G2-R58：范围与R57来源绑定

已在唯一批准路径新增合成Windows Job资格检查驱动，完成纯静态源码装配审查。总体状态：**R58_SINGLE_FILE_SOURCE_ASSEMBLED_EXECUTION_PREFLIGHT_BLOCKED**。

## 授权与唯一工程文件

R58附件明确批准单文件实施及静态验收；R57申请和裁决作为范围依据。文件创建前不存在，状态已先记录于R58_IMPLEMENTATION_SCOPE_LOCK.json。新增路径：

`D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`

最终SHA-256：`36be4f25a0879149d2cffd56b9e313e5d98ecaba66d911469ca914fca3aa4b12`；66,268字节，1,234行。完整源码快照和从空文件生成的Diff在sources/NEW_SOURCE.py.bytes、NEW_FILE.patch。

NEW_PYTHON_FILES=1；EXISTING_SOURCE_MODIFICATIONS=0。开发期间仅编辑这份本轮新增文件。其它工程源码和历史文档未改动。

## 既有冻结输入

R57的103份实际交付已完整按字节读取，JSON解析并逐文件核对其最终锁。R57 SOURCE_LOCK摘要为fe61086e286a790e53e276bb99a5e6d87655461ea71a6f8d9c506b344e09ca35。

H仍为c35a14c65a4d7d75394663c2e418d9b91d0c0eda797290bf8440844dda85b094；R55验证文件仍为40debfdd5369359c0ca724e9466866b74f89ef5228b4cd6ffd0020eb3d102178。Driver、Runner、Supervisor与Python仍使用R57完整pin。

R57的2913项保护记录加入其103份交付后，本轮保护域为3016项，含58份历史来源锁及5项既有缺失状态。原28/54身份、14模板/20变体及12条需求沿用历史字节，全部NOT_RUN。

## 执行边界

新驱动未导入、未编译执行、未运行--help或角色入口。Native Probe、目标Win32调用、Job、合成Child、真实H、Driver.main、动态测试、资源采样及ETW均0。用于文件/AST/JSON/哈希和官方文档归档的静态工具进程与受控测试角色分别登记。

资源批准值8个null；APPROVED_RUNS=0；EXECUTION_AUTHORIZED=false；真实argv=null。2MiB、32MiB、10000及90/115/120秒合同保持。20/25/30为同一合成场景内部的更严格准入阶段，无新增grace。

本轮属于成熟Windows工程资格验证基础设施，原创机制/算法贡献0。任何系统级新机制及业务部署仍遵守既定分离和独立授权门。
