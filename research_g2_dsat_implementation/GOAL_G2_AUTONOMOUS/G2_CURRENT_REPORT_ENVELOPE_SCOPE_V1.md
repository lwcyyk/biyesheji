# 当前Root8/S12原编码器的固定实例及失败容量核算

本轮沿用原通用C记录编码器，新增研究候选0、研究分离主张0。工程源、历史原件、ACL和已发布保护代码保持。仅创建原编码器的离线内存核算夹具；正式Native、P/H/L/W、G/R/O/I创建0。

固定26项physical_source_refs下：manifest/self/python各1，program/joint各1，26项引用，authorization/template各1，故S保留pin≤33。artifacts[8]独立存储。报告前hash_handle调用≤33+3次policy/approval/consume发布+4次两路正常与清理finalize+8次artifact=48。所有O_READ均在hash_handle/read_exact；每次散列至多一个末块、一个EOF和一个计数前失败槽。实际源请求门33554432、块131072给出ReadFile trace≤256+3×48=400。写入在报告前只含三次发布：policy≤65535/8192共8块、固定Approval1块、consume1块，合计≤10。其余trace按Close的更宽行型统一定价，避开历史close160的待证前提。trace总数≤1536。

复制路径来自摘要固定控制输入、固定代码/产物名字，按JSON路径宽≤200计价，该条件须绑定最终执行包。images数组仍按96全存储保守计价。capture_images在首个未匹配项返回，仅该项可能越出固定路径集；清理时原子进程映像查询失败可再产生一个宽字段，另加两个511码元的最宽合法JSON文本。先期self/root路径失败早于Child及images，因此落在同一两项宽字段包络内。宽文本、UTF16非终止raw回退和正常短字段均分别核验。

Root8另用1000条trace、16个映像、160条柄登记、全部宽路径及原始返回槽的保守超集；API_phase_counts的各组求和列按N与DWORD位宽独立上界补足，避免把某个合成分布误作完整最大值。两份原编码器仅将appendf输出接到独立4MiB核算区，原Context/REPORT_CAP仍保留262144。

结果需区分：原编码器宽度实测、源码类别/计数推导、待最终路径与运行包绑定的条件。容量通过只关闭相应字段/记录盒；Python B–H/P37、隐式来源、权源费用和完整R1–R8继续独立核算。
