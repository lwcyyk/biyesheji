# R57取证定位与官方版本记录

官方正文完整归档于official子目录；本轮仅核读与Job/ABI/来源/资源/终止合同有关的章节。实际阅读主题及部分行号见OFFICIAL_DOCUMENTS.json，静态源位置见AST_LOCATIONS.json。原文HTML保持服务器返回字节。提取文本分别记录实际文件摘要与适用的LF规范化内容摘要。

版本信息分列ms.date、updated_at与HTTP Last-Modified；它们描述文档记录。目标机Build及已安装SDK版本尚未核验。页面通用authorization横幅与完整公开正文一并归档；正文参数/remarks/requirements可读。

| ID | 官方来源 | 文档updated_at或ms.date | 本地正文 |
|---|---|---|---|
| W01 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-updateprocthreadattribute | 2025-07-01T18:41:00Z | official/W01.txt |
| W02 | https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs | 2025-07-16T05:03:00Z | official/W02.txt |
| W03 | https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-terminatejobobject | 2024-02-22T19:54:00Z | official/W03.txt |
| W04 | https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-queryinformationjobobject | 2024-02-22T19:54:00Z | official/W04.txt |
| W05 | https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject | 2024-02-22T19:54:00Z | official/W05.txt |
| W06 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw | 2025-07-01T18:41:00Z | official/W06.txt |
| W07 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-terminateprocess | 2026-01-07T18:46:00Z | official/W07.txt |
| W08 | https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitforsingleobject | 2024-11-20T01:20:00Z | official/W08.txt |
| W09 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getexitcodeprocess | 2025-07-01T18:41:00Z | official/W09.txt |
| W10 | https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-closehandle | 2024-02-22T19:54:00Z | official/W10.txt |
| W11 | https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information | 2024-02-22T19:54:00Z | official/W11.txt |
| W12 | https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information | 2024-02-22T19:54:00Z | official/W12.txt |
| W13 | https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex | 2024-02-22T19:54:00Z | official/W13.txt |
| W14 | https://learn.microsoft.com/en-us/windows/win32/sysinfo/acquiring-high-resolution-time-stamps | 2025-12-13T05:09:00Z | official/W14.txt |
| W15 | https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createpipe | 2024-11-20T01:20:00Z | official/W15.txt |
| W16 | https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getprocessiocounters | 2024-02-22T19:54:00Z | official/W16.txt |
| W17 | https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_accounting_information | 2024-02-22T19:54:00Z | official/W17.txt |
| W18 | https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_process_id_list | 2024-02-22T19:54:00Z | official/W18.txt |
| W19 | https://learn.microsoft.com/en-us/windows/win32/procthread/process-creation-flags | 2025-07-16T05:03:00Z | official/W19.txt |
| W20 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread | 2025-07-01T18:41:00Z | official/W20.txt |
| W21 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-isprocessinjob | SOURCE_UNRESOLVED：HTTP Error 404: Not Found；正确入口W26 | — |
| W22 | https://learn.microsoft.com/en-us/windows/win32/procthread/job-object-security-and-access-rights | 2025-07-16T05:03:00Z | official/W22.txt |
| W23 | https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers | 2025-07-01T18:41:00Z | official/W23.txt |
| W24 | https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-getsystemtimeasfiletime | 2025-08-27T22:00:00Z | official/W24.txt |
| W25 | https://learn.microsoft.com/en-us/windows/win32/winprog/windows-data-types | 2026-11-06T18:07:00Z | official/W25.txt |
| W26 | https://learn.microsoft.com/en-us/windows/win32/api/jobapi/nf-jobapi-isprocessinjob | 2024-02-22T19:54:00Z | official/W26.txt |
| W27 | https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getprocessiocounters | 2024-02-22T19:54:00Z | official/W27.txt |
| W28 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread | 2025-07-01T18:41:00Z | official/W28.txt |
| W29 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes | 2025-07-01T18:41:00Z | official/W29.txt |
| W30 | https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-queryfullprocessimagenamew | 2024-02-22T19:54:00Z | official/W30.txt |
| W31 | https://learn.microsoft.com/en-us/cpp/build/x64-software-conventions?view=msvc-170 | 2026-06-02T17:36:00Z | official/W31.txt |
| W32 | https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_accounting_information | 2024-02-22T19:54:00Z | official/W32.txt |
| W33 | https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_process_id_list | 2024-02-22T19:54:00Z | official/W33.txt |
| W34 | https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-initializeprocthreadattributelist | 2025-07-01T18:41:00Z | official/W34.txt |
| W35 | https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order | 2025-04-15T10:05:00Z | official/W35.txt |
| P01 | https://docs.python.org/3.12/library/time.html | 文档URL指定Python3.12版本；具体页面快照见SHA | official/P01.txt |
| P02 | https://docs.python.org/3.12/using/cmdline.html | 文档URL指定Python3.12版本；具体页面快照见SHA | official/P02.txt |

36次成功页面快照对应32个不同URL；同内容的4份复存仅保留采集记录，无新增证据计数。1个错误IsProcessInJob旧URL返回404，按正确jobapi入口取得W26。网络访问仅取官方公开文档，Native Probe/目标网络服务调用均0。

历史保护：HISTORY_BEFORE与HISTORY_AFTER逐项记录2913个原对象，含57份锁和5个原缺失状态。官方原文哈希回读见OFFICIAL_ARCHIVE_READBACK。静态工具异常和换行摘要作用域更正见STATIC_TOOLING_NOTES。

新增计费推导：CONDITIONAL_COST_DERIVATIONS给出226、106+8m、19+K，以及对旧失败cleanup16界的17次纸面反例。它们没有通过运行目标取得，也没有生成测试结果。

本轮归档文件的体积属于静态研究取证。未来执行证据预算仍为2097152字节；没有将公开HTML或历史哈希账本当作受控运行的输出产物或资源采样。
