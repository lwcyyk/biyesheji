# P7固定场景的导入名域及可选引用精简范围

对象为已冻结P7（4020eb28061d0042ad8b75857a02c02e4ff26414d13ad967bdb91d62602e7ad9）、固定CPython3.12.14、固定archive（002cb3…e26）、既有S/Root Win32来源保管基线。研究候选、创新机制与分离主张0。

固定Native试验输入域：现有S按canonical JSON产生的UTF8 Policy/Approval；固定UTF8源码和协议、UTF16LE Win32字符串、固定ABI模块名g2_platform_abi；命令为-I/-S/-B/-X utf8和固定pycache_prefix；两项Windows环境变量；标准Builtin/Frozen/PathFinder及无外来hook。该描述选择本次试验输入，没有改写一般CC01资格域，也没有缩小其原文/编码保真义务。未来实际Policy/Approval和正式证书仍须绑定此输入域后单独资格化。

普通路径：完整原stdlib源码图包含argparse→shutil→bz2/lzma；P7继承P4的formatter_class，始终构造width80。原HelpFormatter.__init__仅在width is None时import shutil。该边排除后完整静态模块图不再包含两扩展，P7新增ast/_io/zipimport/linecache原先已在参考闭包中。

动态值域需逐项闭合：

- encodings.search_function仅接收上述固定编码及同一冻结源码的编码声明；元数据/error字符串不是模块名输入。
- warnings._getcategory由-W/sys.warnoptions启动入口调用；本域warnoptions空，原Driver没有选择/设置该动态category的入口。
- traceback的ImportError建议仅重新请求已失败的导入名；若名域对普通导入、固定编码和ABI入口封闭，则该分支不扩展到_bz2/_lzma。任意人造ImportError(name='bz2')属于本子域以外，不得当作已排除的实际输入。
- importlib的通用分发和源码loader请求来自同一名域。Driver使用固定spec_from_file_location加载已完整pin的ABI，不使用用户提供的模块名。
- ABI源PyInit路径不调用PyImport；buffer与scalar适配为原Driver定义。完整C/平台源资格仍与此语言级说明分开。
- P7源码视图只调用原ZIP reader.get_source，读取的是数据而非exec/import64个模块；固定ZIP解压为zlib路径，两种压缩扩展没有被该准备过程请求。

这是一份明确条件的源码/值域证明范围。运行正常例、有限错误例及静态边消失不能替代任意环境/任意hook下的全域证明；正式full_G4与R1–R8继续false。

允许本轮的新来源组件数据变体：从26个physical refs中精确删除_bz2.pyd、_lzma.pyd两行，保留原文件与原26行catalog。新variant使用全新目录、原S15/Root11/P7对象，实际逐项核对其剩余来源及映像；P/H/L/W和正式Native0。此举只激活来源组件的24行数据范围，正式Native输入精简仍为未生效。

理论源正文节省：两文件88880+168240=257120字节；若S和四角色原5次来源验证均完成，对应1285600字节；metadata、JSON长度和失败分支另计。原2MiB/32MiB、八类null、独立一次正式额度保持。
