## Material Passport

- Origin Skill: academic-research-suite / experiment-agent
- Origin Mode: validate
- Origin Date: 2026-12-02
- Verification Status: ANALYZED
- Version Label: g2_memory_terminal_v1

## 本轮实证范围

两个独立具名控制各运行一次，固定触页16MiB。沿用普通基础设施宿主和私有Py312，合成数据不含生产业务或原件。
109项来源在创建前按冻结目录核验并持有，原进程柄覆盖整个观察与终态采集，全部来源最后释放。

| 案例 | 退出码 | 保持分配时当前WS | 终态生命周期峰值WS | 终态当前WS | 终态峰值Pagefile |
|---|---:|---:|---:|---:|---:|
| NORMAL_RELEASE | 0 | 31330304 | 31330304 | 32768 | 25763840 |
| PLANNED_STOP | 3422704898 | 31309824 | 31309824 | 32768 | 25726976 |

数值单位为字节。终态查询成功且峰值保留，但当前工作集已降至32768字节。
这两条实际控制反驳“终态当前工作集能够上界该进程完整生命周期峰值”的断言；它们未证明连续内存强制限制。
正常/预定停止的身份、真实退出码、原始stdout/stderr及EOF均在原柄释放前确认。
所列单调时间只覆盖定义的案例区间，全部失败路径的严格120秒合同继续UNKNOWN。

## 统计与复现状态

每案例n=1，描述性记录；未计算p值、置信区间或总体效果。未为复现而重跑已完成额度。
Reproducibility: CANNOT_VERIFY — repeated-run verification not performed。冻结源码、输入、命令和原始输出可供未来独立审签复现。
Fallacy Scan: 11/11 checked；详细逐项评估见同名JSON，固定构建/输入域和工程迭代局限保留。

## 研究结论索引

原件恢复、来源正常保管与受控停止、终态采集和预算适用条件的证据分级见 G2_EMPIRICAL_RESEARCH_CLAIMS_V1.json。
V3原诊断R5旁路缺测仍保留，本独立夹具只补充观察接口与收尾方法，未替代该次缺失样本。
正式Native0/剩余1；14/20和原28/54尚未运行，完整G2目标未完成。
