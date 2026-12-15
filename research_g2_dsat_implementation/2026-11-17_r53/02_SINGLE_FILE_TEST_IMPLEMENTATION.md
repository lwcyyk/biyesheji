# G2-R53：单文件实现与测试身份

14个case_T入口全部调用同一exercise装配流程，worker按冻结CASE_VARIANTS顺序逐项分发。20个变体各调用一次真实main的代码路径已经存在，实际调用次数为0。

| 原R52新规格ID | 实现函数 | 变体数 | 独立责任 | 当前状态 |
|---|---|---:|---|---|
| R52-MF-T01 | case_T01 | 1 | real formatter and D1 dual file | NOT_RUN |
| R52-MF-T02 | case_T02 | 1 | primary formatter Exception and original marker | NOT_RUN |
| R52-MF-T03 | case_T03 | 2 | PRE/POST status store | NOT_RUN |
| R52-MF-T04 | case_T04 | 1 | formatter marker store | NOT_RUN |
| R52-MF-T05 | case_T05 | 2 | PRE/POST diagnostic store and attachment marker | NOT_RUN |
| R52-MF-T06 | case_T06 | 1 | RESULTS after open before write | NOT_RUN |
| R52-MF-T07 | case_T07 | 1 | RESULTS after write+flush before native fsync | NOT_RUN |
| R52-MF-T08 | case_T08 | 1 | EARLY after write+flush before native fsync | NOT_RUN |
| R52-MF-T09 | case_T09 | 1 | STATE write refusal causing D2; D1 retained | NOT_RUN |
| R52-MF-T10 | case_T10 | 3 | formatter BaseException | NOT_RUN |
| R52-MF-T11 | case_T11 | 3 | callback BaseException | NOT_RUN |
| R52-MF-T12 | case_T12 | 1 | outer formatter failure | NOT_RUN |
| R52-MF-T13 | case_T13 | 1 | diagnostic attachment marker fails | NOT_RUN |
| R52-MF-T14 | case_T14 | 1 | all-synthetic positive control | NOT_RUN |

T03/T05各有PRE_STORE与POST_STORE，T10/T11各有SYSTEM_EXIT_0、SYSTEM_EXIT_17、KEYBOARD_INTERRUPT，其余10项各一变体，共20。12条要求通过R53_TEST_IMPLEMENTATION_MANIFEST.json和R53_VARIANT_MAPPING.json沿用R52关系，没有新增或删除原责任。

## 真实main与受控输入

Subject.assemble从冻结Driver绝对路径读完整原字节，核验完整SHA后在非__main__模块名下compile/exec，检查main的co_filename、co_firstlineno及原globals身份。没有复制或改写main、AST、字节码或其ERROR状态机。

指定全局边界按R52替换：局部audit、局部来源/批准输入、独占目录预留、惰性target、合成suite、原formatter和emitter外包一层观察/注入。成功分支委托原formatter、原emitter和原close helper。Runner原装载函数保持未调用。

原TEST_IDS常量保持，合成callback使用相同顺序。负向变体中第一项合成返回、第二项抛冻结异常、后续26项保持未调用；正向对照28项均合成返回。LOCAL_SCOPE和LOCAL_RESULTS必须标注original28_and54=NOT_RUN，内层原ID的合成PASS/ERROR均限定于本次unit输入。

源码中未来执行的PASS字符串属于Oracle输出逻辑；本轮交付清单的execution_status统一NOT_RUN，没有实测PASS/FAIL结果。

故障37次、callback66次是冻结输入的未来预计计数。worker在全部完成时检查精确总量，参数化数量没有作为实际运行次数登记。
