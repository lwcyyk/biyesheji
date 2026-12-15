# FAST_EXEC_RESULTS

2026-11-17；专项类别 `EXPLORATORY_F1F4_SMOKE_ONLY`。最终结果：**EXPLORATORY_PREFLIGHT_BLOCKED / NOT_FORMAL_ONLY_QUALIFIED**。模型、参考、WSL、容器和服务启动均为0；实际性能与验证轨迹尚待取得。

## 1. 本次两份输入与冻结摘要

|项目|实际冻结输入|字节|SHA-256|结果|
|---|---|---:|---|---|
|正式F1：D1有限模型|SMOKE_UNKNOWN.json|252|6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181|一致；未运行|
|正式F4：D2有限模型|COST1.json|3362|4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c|一致；未运行|

本报告的正式F1/F4与Closure-Separation中的关闭查询族F1分开命名。两份输入原路径见[目标来源锁](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-01/evidence/SOURCE_AND_INPUT_LOCK.json)，原字节副本保存在evidence/selected_inputs。只核验这两份输入、六份关联源码及guard依赖；源码均符合冻结SHA。92清单只用于定位这两项，未扩展执行或重扫全历史。

F1原参数为O→C、limit=1、mutant=none、allow_business/abort/recovery=false，原soft_pop_limit=12000。F4为实际COST1游戏，既有check_case按h=0/1/2及m=0…20比较DP、压缩DP与直接参考，保留其累计z+fee语义。上述均为已冻结范围的静态识别，运行结果保持空。

## 2. 首个阻断与停止

**唯一首个阻断：现有冻结入口缺少独立的单输入探索路径。**

- 具体文件：[run_batch.py:5](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/run_batch.py:5)。模型导入前调用require_formal_admission。
- 实际失败条件：[guard.py:513](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:513)要求当前FORMAL controller ticket、原C00–C12校准/资源收据及C09/MR等旧门；run_batch第25–34/59/65行安排整批任务，第38行重新写其配方输入，只有session选项，没有本次两个原JSON的选择入口。当前授权精确覆盖两例。
- 当前已有能力：模型/monitor/独立参考函数及两份JSON完整存在；旧完整入口也存在。F1.run需要budget，f1_check导入guard；compare也绑定旧guard.ROOT/write/digest，函数本身没有独立CLI。直接写调用片段将形成新的driver/adapter，触及本轮明确排除范围。
- 唯一最小下一动作：单独审议单文件探索入口的静态维护许可，见[NEXT_SINGLE_ACTION.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-01/NEXT_SINGLE_ACTION.md)。原gate保持原样。

这是源级预检失败。guard未被导入、旧入口未被试跑，CONTROLLER_CONTEXT_REQUIRED等是源码可达拒绝条件，未被伪称为本轮观察到的异常。已触发停止规则4/5，随后仅编制交付材料。

## 3. 八项硬条件及环境

|条件|本轮证据|
|---|---|
|1 源码一致|PASS_STATIC_BYTES：六份直接关联源码＋guard依赖|
|2 输入一致|PASS_STATIC_BYTES：两份实际JSON|
|3 原有最小入口|FAIL_STATIC：首个阻断，见上|
|4 OS内存/CPU/墙钟|NOT_REACHED；未配置或验证硬界|
|5 子进程停止/回收|NOT_REACHED；工作进程0|
|6 输出/临时对象总容量|NOT_REACHED；仅创建行政报告目录，未建立worker写入沙箱|
|7 原输入/历史账保全|预检写入限本目录；原执行入口的隔离尚未准入|
|8 独立类别政策|用户明确授权已成立；冻结程序缺相应入口，新driver/adapter仍待独立许可|

主机实见Windows10.0.26200，行政Python位于C:/Program Files/Python314/python.exe；Get-Command发现wsl.exe、docker.exe和Windows timeout.exe。工具路径存在只证明安装线索；本轮没有调用WSL/Docker，Windows timeout.exe的等待功能也未充任worker硬限时。guard源码绑定Linux3.12.3及原namespace；本轮没有断言整个平台缺资源隔离能力，也未在入口阻断后继续做平台选型。

临时目标仍要求每例≤60s、≤512MiB、业务子进程0、stdout/stderr各≤8MiB、总文件/临时对象容量可强制，旧适用更严格值优先。**这些值尚未安装或验证**；内存、CPU、墙钟、清理和聚合输出保护全部须在未来任何模型进入前有实际凭据。

## 4. 命令、输出与资源记录

|字段|F1 SMOKE_UNKNOWN|F4 COST1|
|---|---|---|
|实际模型命令|未执行（null）|未执行（null）|
|返回值/退出码/耗时|UNKNOWN；未启动|UNKNOWN；未启动|
|峰值/可信访问量|UNKNOWN|UNKNOWN|
|原始stdout/stderr|未产生|未产生|
|独立检查|NOT_RUN；monitor与transition guards分离；edge replay仍用同一模型关系|NOT_RUN；DP与直接policy/trace参考分离|
|真实模型反例|未检验|未检验|
|分类|EXPLORATORY_PREFLIGHT_BLOCKED|EXPLORATORY_PREFLIGHT_BLOCKED|

已有完整入口形状只从guard第879行记录：`/usr/bin/python3.12 -I -S -B <frozen-source>/run_batch.py --batch-root <old-bound-runtime-root> --session 1`，**本轮执行次数0**。它不能作为此次两例授权的命令。

行政操作为PowerShell读取/定位、Get-Command和内联`python -X utf8 -B -`的JSON解析、字节哈希及新报告保存；没有业务模块导入。空资源字段表示未观测，不能写成0峰值或0次模型访问。完整机器记录见[PREFLIGHT_RESULT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-01/evidence/PREFLIGHT_RESULT.json)及[源码定位摘录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-01/evidence/ENTRY_EXCERPTS.txt)。

## 5. 十问逐项答复

|问题|答复|
|---|---|
|1 原创路线停止？|已冻结CURRENT_CANDIDATE_NOVELTY_NO_GO，COVERED_BY_G、严格实例0、实施门CLOSED。|
|2 F1能原样单例执行？|模型函数/输入原样可定位；现有可执行入口缺单例探索路径，未取得可启动资格。|
|3 F4能原样单例执行？|COST1、DP和参考原样存在；同样缺此次独立入口。|
|4 实际运行模型？|0。|
|5 分别结果？|两项均EXPLORATORY_PREFLIGHT_BLOCKED。|
|6 原始输出及资源？|模型输出未产生；真实模型耗时/峰值/可信访问量均UNKNOWN。|
|7 真模型反例？|本轮未检查；没有可报告的新模型反例。|
|8 探索/正式？|探索性预检，NOT_FORMAL_ONLY_QUALIFIED；正式有限验证仍UNRUN_RESOURCE_GATE。|
|9 论文贡献？|条件安全证明、累计费用语义及反例、固定接口不可区分性和G覆盖、限定历史专项证据，详见贡献裁决。|
|10 下一唯一事项？|独立审议单文件探索入口的最小静态维护许可。|

保持FO-P2=BLOCKED_NOT_EFFECTIVE、FO-P3=PREPARED_NOT_SUBMITTABLE、FORMAL_ONLY_RESOURCE_GATE/RESOURCE_GATE_PASS=NOT_OBTAINED、PASS_FORMAL_ONLY/PASS_BOUNDED为空；P2-7/9/12均UNDECIDED，批准/生效标志false。原212MiB/256政策、全部null资源值、B1/MR和D1/D2条件结论原样保持。新源码0、模型/参考运行0、资源测量0、T0/正式预算账创建或重开0。原已覆盖候选保持停止。
