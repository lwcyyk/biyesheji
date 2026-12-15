# 下一项行动

**将专用 `RootDirectory` 的 backing mount 本体配置为只读，再验收一次无模型 T1。** 本轮仅剩 ID 671，worker 看到的 `/` 仍为 `rw`。建议下一轮将空根放在本项目专用临时挂载上，预置目录和绑定目标后单独设为只读，再保留独立的可写工作 tmpfs。验收只看新的 worker mountinfo、工作区写入哨兵与实际退出清理。该调整尚未实测。 [实际剩余挂载](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_MOUNTINFO.raw) · [冻结判据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:197)

最小独立授权仅需覆盖该临时根的单挂载只读设置和一次新的无模型 T1。本轮唯一一次复验已用尽。
