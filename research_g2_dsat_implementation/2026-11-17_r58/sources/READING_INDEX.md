# R58来源与定位

工程源与完整快照/Diff：R58_SOURCE_LOCK、R58_CODE_DIFF、NEW_SOURCE.py.bytes、NEW_FILE.patch。AST_AND_CALL_GRAPH使用qualified_name区分类方法和嵌套函数，未导入目标。

R57_COMPLETE_READ保存103份既有交付的完整读取/摘要记录；HISTORY_BEFORE/AFTER逐项保留3016项历史对象，58份旧锁与5项原缺失状态。

R57官方规范沿用其锁定归档；本轮按新增OpenProcess/DuplicateHandle和同步管道前提，补核以下4份官方文档，仅静态读取：

- W58-01：https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle；版本字段{'ms.date': '2018-12-05T00:00:00Z', 'document_id': 'a43c9841-b5be-55a0-8749-e7fb4d0885c3', 'updated_at': '2025-05-21T02:36:00Z'}；获取时间2026-11-17T09:40:37.542730+00:00。
- W58-02：https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-openprocess；版本字段{'ms.date': '2018-12-05T00:00:00Z', 'document_id': 'aac63d30-8bcb-ad7d-377d-e6052687619b', 'updated_at': '2025-07-01T18:41:00Z'}；获取时间2026-11-17T09:40:38.329952+00:00。
- W58-03：https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile；版本字段{'ms.date': '2024-10-02T00:00:00Z', 'document_id': '30ca3e45-c1de-0466-8c92-ec6f57c40d7f', 'updated_at': '2025-07-22T13:42:00Z'}；获取时间2026-11-17T09:40:39.178202+00:00。
- W58-04：https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile；版本字段{'ms.date': '2025-02-28T00:00:00Z', 'document_id': '7c9a8b56-357c-1917-3bc8-9823b5ad1d60', 'updated_at': '2025-07-01T18:41:00Z'}；获取时间2026-11-17T09:40:39.924700+00:00。

RESOURCE_INTEGER_DERIVATION是本源码的纸面计费，没有执行目标、模拟Native或创建进程。FUTURE_COMMAND_CONTRACT只是Parser语法，UNAPPROVED_POLICY_TEMPLATE的八类批准全null，actual_argv与Build缺失，运行0。

静态元数据ValueError及本轮新增文件内的最后审查修正在STATIC_TOOLING_NOTES说明。静态归档体积与未来运行证据2MiB合同分别管理；没有通过新增归档修改原预算。
