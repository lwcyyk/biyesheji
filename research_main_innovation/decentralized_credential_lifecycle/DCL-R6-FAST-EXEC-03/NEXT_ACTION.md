# 下一项行动

**由 Ubuntu-24.04 的系统管理方为冻结探索入口完成一次外部监督资格验收并发布记录。** 当前首个阻断是 `/run/dcl-fo-exploratory/provider.json` 与父目录缺失。入口要求从 root 控制的路径读取该记录，并核对当前启动代次及原始资格证据。现有账号可读取系统状态，`/run` 由 root 管理。〔[实查记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-03/evidence/PLATFORM_PROBE.json)〕〔[入口检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:142)〕

最小独立授权限于由已获准的 Ubuntu 系统管理方使用现有 systemd、cgroup v2、RLIMIT 和私有有界临时工作区，在该发行版内建立临时外部资格配置，运行必要的无模型负向测试，并在实际通过后发布 root 所有的资格记录及证据。若由 Codex 执行这项管理操作，则需要单独授权 Ubuntu root 权限，范围仅涵盖上述资格操作和临时运行目录。现有 `FAST_EXEC_03_EXPLORATORY_RUN_ONLY` 已覆盖两次有条件的模型实验，无需重复申请同一模型范围。〔[冻结外部绑定条件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/FUTURE_EXTERNAL_BINDING_REQUEST.json)〕

完成标准是实际验证 60 秒墙钟、512 MiB 内存及冻结配置的 CPU、PID、FD、双流和聚合临时空间上限，同时取得停止、回收与原件导出证据；资格记录绑定当前启动代次和冻结入口版本。发布通过状态必须以实测为依据。
