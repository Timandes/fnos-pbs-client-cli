# 更新日志

本文件记录 fnOS 应用包的版本变更；上游 Proxmox Backup Client 的版本单独列出。

## 0.1.0 - 待发布

首个版本，面向 x86-64 飞牛 fnOS。

### 功能

- 提供独立、离线安装的 Proxmox Backup Client 命令行 FPK，包含上游静态软件包 `proxmox-backup-client-static` **4.0.11-1**。
- 应用 ID 为 `cn.timandes.fnos.pbs-cli`，显示名称为 `Proxmox Backup Client`。
- 通过 fnOS 的 `usr-local-linker.bin` 注册 `proxmox-backup-client` 系统命令，以应用账户运行，无图形界面或后台服务。
- 安装不添加 APT 源，也不执行 Debian 软件包维护脚本；保留上游版权和许可证声明。

### 构建与验证

- 固定上游软件包版本、下载路径、SHA-256 和对应源码提交；解包前验证 Proxmox 密钥环、仓库签名、索引及软件包标识。
- 检查客户端为 x86-64 静态 ELF，使用官方 fnpack **1.3.3** 打包，并重新读取 FPK 核对客户端和版权声明。
- 提供打包、签名包结构及发布拦截检查的自动化测试。
- GitHub Actions 在拉取请求及 `main` 推送时执行构建检查；`main` 推送或手动运行支持构建签名包，并提供保留 30 天的 FPK 和 SHA-256 下载产物。
- 正式 Release 校验标签与应用版本一致，并要求同一 Release 提供经审查、与固定二进制对应的源码归档及校验信息。
- 自行编写的打包脚本、测试、工作流和文档采用 Apache-2.0；上游程序及依赖保留各自许可证。

### 升级提示与已知限制

- 安装过应用 ID 为 `fnos-pbs-client-cli` 或 `fnos-proxmox-backup-client` 的旧调试包时，应先卸载旧包，再安装本版本，避免重复注册同名命令。
- fnOS 实机安装、命令链接、备份和恢复，以及正式 Release 的完整签名上传流程尚未验证。
- 当前仓库尚未提供经审查的 `upstream/release-source.lock.json` 和对应源码归档；正式二进制发布仍需完成 README 中的源码审查和发布准备。
