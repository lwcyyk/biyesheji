# 主文档核验边界

以下原始文档用于接口语义核验，当前部署资格只由本地证据决定。在线systemd文档标示262，TR-A2保存版本255.4-1ubuntu8.18；本轮引用冻结源码已经使用的通用属性，未据新版本API扩大能力。

|编号|原始文档|本轮使用的窄结论|
|---|---|---|
|N1|[fallocate(2)](https://man7.org/linux/man-pages/man2/fallocate.2.html)|成功的范围预分配可保障该范围后续写入的容量；新临时inode、其他目录及后端前提仍需各自证明。|
|N2|[fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html)|文件与目录持久化需分别考虑；同步可报告EIO或ENOSPC。|
|N3|[pidfd_open(2)](https://man7.org/linux/man-pages/man2/pidfd_open.2.html)|可读就绪支持退出观察；对子进程的waitid另有亲子条件，普通非父观察者无法据此取得原waitpid状态。|
|N4|[wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html)|wait/waitpid取得调用者相应子进程的状态；需保持真实亲子与可等待关系。|
|N5|[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)|populated描述相应子树是否有活进程，观察范围随实际组层级确定。|
|N6|[systemd D-Bus](https://www.freedesktop.org/software/systemd/man/latest/org.freedesktop.systemd1.html)|ExecMain字段提供管理器已知的服务主进程信息；持久收据需额外来源和实例绑定。|
|N7|[systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)|单位被卸载后内存中的执行结果会丢失；日志子系统的保留另需合同。|
|N8|[truncate(2)](https://man7.org/linux/man-pages/man2/ftruncate.2.html)|改变逻辑长度的接口语义应与物理范围预分配的能力分开核验。|
|N9|[ext4](https://docs.kernel.org/admin-guide/ext4.html)|ext4具有delalloc配置；本轮Linux实际挂载类型与选项保持未知。|


Linux文件系统、mount选项、VHD宿主卷映射和持久日志配置本轮均未查询。
