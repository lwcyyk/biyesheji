# Existing pipe and interpreter output accounting prerequisites

本条为已读取的微软原始文档的短摘要和本地源码推导，保留来源链接；没有把文档摘要冒充网页原始字节快照。

1. [CreatePipe](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createpipe)：nSize用于建议缓冲机制，实际选择由系统完成。失败时输出柄内容不可据以推定归属。读写句柄及写满等待规则应按其实际对象核验。
2. [Anonymous Pipe Operations](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)：匿名管道以字节流通信；同步写会等待数据写入或失败。匿名管道使用唯一名称的命名管道实现，适用的查询可由实际原柄进行。
3. [CreateNamedPipeW](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createnamedpipew)：写额度不足时，系统可扩展缓冲并使写操作等待读取释放额度。因此，初始建议大小或一次空闲quota查询不能单独证明全过程的固定最大队列或累计写入。
4. [FilePipeLocalInformation](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fscc/de9abdc7-b974-4ec3-a4dc-42853777f412)：该信息区分保留quota、当前可读数据、剩余写额度及端点。字段含义支持观测，动态全过程上界仍须独立证明。

本地P12原Bus.reader的unframed分支每次请求4096，capture_raw在首个超出stderr.raw4096的分块处保存完整拒绝块后抛错。原内存夹具实际收8192，其中4096位于raw_err，另4096位于full_refused_chunk_hex及last_raw_hex，并保留两个原io_results。该返回字节界只覆盖这个读者已取的数据，尚未读取和在途的生产者输出另计。

P12只修复显式文件/管道的请求量预留；原C解释器异常输出直接使用stdio，未经过Native.bytes_write。受控W回放的显式计数3412，必须保留的异常成员10991，总下界14403，原C完整实际辅助输出16540。它检验原方法与受控元数据提供者，真实Windows联合可达性未知。其结果排除了只把显式Meter当作完整输出账的推断，没有证明实际正式W或联合预算超限。
