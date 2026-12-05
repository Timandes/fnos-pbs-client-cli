# Proxmox Backup Client（飞牛 fnOS）

这是一个面向飞牛 fnOS 的第三方打包项目，仅包含 Proxmox Backup Client 命令行客户端，不含图形界面或后台服务。安装无需联网，不会添加 APT 源或执行 Debian 软件包维护脚本。本项目并非 Proxmox 或飞牛 fnOS 的官方发布。

版本变更见 [更新日志](CHANGELOG.md)。

## 用户手册

### 安装

本包面向 x86-64 版飞牛 fnOS，已由维护者完成真机验证，确认可以正常工作。在应用中心选择「手动安装」，导入合适的 FPK。未签名的 `--nosign` 包仅用于本地调试，请勿发布或分发。

> **已装过旧调试包？** 如果装过应用 ID 为 `fnos-pbs-client-cli` 的旧调试包，请先卸载旧包，再安装新包。新旧 ID 会被 fnOS 视为不同应用，不会原地升级；先卸载可避免两个包同时注册同名系统命令。

### 运行命令

安装时，软件包通过 fnOS 自带的系统链接机制注册原命令名 `proxmox-backup-client`，预期链接位置为 `/usr/local/bin/proxmox-backup-client`。软件包不编辑系统或用户的 `PATH`，也不创建其他命令别名。

```sh
proxmox-backup-client version
```

若当前 shell 的 `PATH` 不包含 `/usr/local/bin`，可直接使用软件包内的绝对路径：

```sh
/var/apps/cn.timandes.fnos.pbs-cli/target/bin/proxmox-backup-client version
```

### 许可证

本仓库自行编写的打包脚本、测试、工作流和文档采用 [Apache License 2.0](LICENSE)。本仓库不包含 Proxmox Backup Client 的源码或二进制。

FPK 中另行打包的 Proxmox Backup Client 是独立的上游程序，保持 [AGPL-3.0-or-later](https://www.gnu.org/licenses/agpl-3.0.html) 及其所含第三方组件各自的许可证；本仓库的 Apache-2.0 不适用于它们。打包会保留上游 Debian 软件包的版权和许可证声明。公开分发 FPK 时，仍须履行相应的许可证义务，包括提供与该二进制对应的源码和必要的构建材料。

## 开发文档

构建、测试、签名和发布流程见 [开发者手册](docs/development.md)。
