# 通用基线的同进程 ABI 重复读取修正

## 输入实例与计量前提

输入族：同一已完成 admit 的 Policy 对象，唯一 ABI 引用大小 B，当前固定 B=28160；来源实际由独立 S 持有不可改写的物理对象与命名空间，持续至该角色退出。四角色分别只有一次 Native 构造。来源保管资格须为真实证据，JSON布尔本身不能建立该资格。

指标：当前 P 的 R2 read_bytes（len(raw)），read_input 调用数及其 d+5 个显式 I/O；请求字节另列。当前实现同一角色在 admit 和 _load_direct_abi 各完整读取一次，具体实例为2B。最强通用方法为持续不可变来源保管加单进程已验证事实复用，需B。修正后的基线预计同为B，对该最强通用方法的研究差距为0。本项没有达到正研究分离门，研究新候选实施数量保持0；这里仅修补已选通用工程基线中的重复动作，研究贡献不使用这项修补。

## 唯一源改动

从P2派生 tests/test_job_membership_native_qualification_zip_control_v3.py，SELF绑定未来g2_native_job_zip_control_v3.py。只改admit和_load_direct_abi：

- admit入口清除上次私有事实，保留原来的所有读取、原文、来源、资源及格式检查。
- 原verify_module_origins成功之后，只有physical_provider_authority_qualified与runtime_pin_lifetime_qualified均true、ABI引用唯一时，存放同一Policy对象和已完整校验的引用浅副本。
- 加载器保留原全部条件。私有事实匹配同一Policy对象、同一精确引用及上述资格时，省去第二次pinned；其余情形执行原pinned。

原validate_limits、controller、Native类、全部编码/证据函数、main和entered_main保持AST。Policy/Approval原字节及完整Hex义务保持。旧P2/S9/Root5原字节保持。ABI首次完整读取保留，源码与所有标志继续实际冻结。G4、B–H、R1–R8完整资格继续false。

## 适用性与失败

这沿用原加载器已经要求的独立物理来源和不可变命名空间，保管尚未建立时无法据此批准正式运行。重复读取同样存在最后一次散列与真正加载之间的间隔，完整G4仍由独立保管承担。可变来源场景继续属于资格失败；缺少保管资格时原读取能够发现的字节变化仍应拒绝。

内存对照只执行提取的生产函数片段及原pinned校验，使用固定28160字节数据，不加载pyd，不导入项目模块，不执行Native、controller或main。覆盖私有事实不存在、同对象命中、不同对象、引用变化、资格缺失、提前拒绝清理及verify_module_origins失败。统计第一份完整读取和被省去的第二份，禁止重复扣减。对四角色的候选节省为112640字节，需扣除新源码实际增量；新输入和全失败费用继续待核。
