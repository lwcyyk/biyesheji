# G2-R51：失败隔离、登记与持久化不变量

R51_RESULT_REGISTRATION_CONTRACT.json给出P1—P7，R51_FORMATTER_FAILURE_MATRIX.json列出10条实际源码路径。证明基于冻结源码、现有plain dict结果行和无未经批准外部修改的前提；未执行注入。

## 结果保持

status写入完成后，formatter失败、诊断挂接失败及诊断状态写入失败都没有后续status=PASS/NOT_RUN赋值。成功分支break，失败分支raise离开该循环；原结果行没有替换。诊断生成/挂接只影响诊断字段，不能抹去已登记ERROR。

结果已观察、已登记、已写入与持久化分别管理。catch入口给出已观察事件；status赋值返回给出内存登记；只有原emit_owned_evidence执行全长write/flush/fsync返回后才具有相应确认前提。源码没有新增RESULT_PERSISTED或durability=true标志，原actual_exit_observed=NOT_MEASURED/native_durability_proved=false保留。

## Formatter失败

原错误E1仍由相同handler持有，formatter错误E2裸抛到原outer处理。case保留ERROR及原文未保留标记。outer生成的是E2的描述符，未被放入case.failure冒充E1；其context可能携带E1，但完整L0对应仍未证明。

BaseException从formatter抛出时同样先标记、后裸抛；原outer只捕获Exception的规则未变。普通Exception走失败处理，非Exception的传播/退出代码保持原语义，不能由此声明所有native退出必定非0或视作全量PASS。

## 登记自身失败

原status赋值在formatter try之前。若该赋值抛出，primary formatter没有执行；普通错误由原outer处理，实际行状态保留，可能仍RUNNING。代码没有虚报登记成功或持久化确认，也没有让primary formatter成功掩盖登记失败。

给定现有plain dict/key结构，正常赋值路径清晰；极端资源/中断或结构损坏无法保证任意元数据都能被登记。此分支保持不完整，不增加第二结果接口。

诊断挂接失败与结果状态登记失败分开：前者status已ERROR、D可能已生成，使用UNCONFIRMED避免误报已挂接或未挂接。新marker写入也可能失败，此时已完成的ERROR仍在，异常context继续传播；没有吞掉marker异常或自动重试。

## 次数与费用

失败case的ERROR登记至多尝试一次，primary formatter和诊断挂接也各至多尝试一次；前序失败会跳过后续动作，outer最多再格式化一次。原写入claims/预算与费用函数均未修改，已消费权限保持关闭。marker只有一个key/一次赋值路径，仅表达诊断可用状态。

实际动态登记失败、writer持久化失败与BaseException传播仍需独立验证。原G2完整L0/Formatter/Unicode、args/OS/frame/source/text义务保持未完成状态。
