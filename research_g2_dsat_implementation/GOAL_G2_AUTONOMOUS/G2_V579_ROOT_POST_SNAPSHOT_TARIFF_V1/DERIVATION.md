当前ROOT正文静态界128513已在V578闭合。本项继续核对快照后的发布与已知句柄关闭，复用当前源码，暂不改变任何源码、cap或正式批准值。

普通publish源码是固定顺序：CREATE_NEW1、首次file_identity4、ceil(n/8192)次WriteFile、flush1、第一次close1、重开1、再次file_identity4、ceil(n/131072)次正文ReadFile、EOF1、same_file_end2、第二次close1。除正文分块外合计16。release_all只对尚未发出关闭的live槽发一次CloseHandle，至多L；create_sd还需一次LocalFree。成功后缀为16+W+R+L+S。

deferred分支先发正文：open1、identity4、W次write、flush1、same_file_end2、close1，固定9+W；sidecar由普通publish处理，claim不足384字节，1次write和1次正文read，即18次。因此合计27+W，再加L+S。当前n≤128513使W≤16、R≤1；L≤64、S≤1，普通上界98，deferred上界108，与root_report中的公式一致。

每个首失败前缀只能停止后续操作；尚未关闭的临时写/读柄由release_all承担，成功路线中已有的对应close覆盖这项额外清理。发过但未确认关闭的槽不会重发（issued位检查），其所有权继续UNKNOWN。此计数不把未知关闭改写成成功，也不证明Root进程当前原柄的退出。若子树仍UNKNOWN，ROOT在发布后用一次已预留Sleep调用保管，关闭L路线不执行；持续时间不受这个调用数上界证明。

普通成功的新增显式Source ReadFile请求为n+1，metadata2224；deferred生产者仅读回claim+1，metadata3360，正文n+1由独立keeper承担，不能省略。写入普通n，deferred n+claim。R7磁盘保留至少普通1文件或deferred2文件；原有raw、失败追加/全局资源另加。正文和claim在原始缓冲区之外的全部resident/内核页不由磁盘长度推出。

剩余硬门是快照前已消费的同构建tail数/时钟与post-snapshot108及独立keeper验证的联合准入；现有逐调用close预留无法替代整个发布后缀的额度。当前正式R2/R7/R8仍null，此界仅提供选定源码后缀计数，不宣称完整失败资源闭合。无角色或原始实验执行。
