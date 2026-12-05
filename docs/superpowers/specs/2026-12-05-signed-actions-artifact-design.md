# 自动构建和下载签名 FPK

## 目标

推送到 `main` 后自动构建、签名并上传 FPK，同时提供手动运行入口。用户从 GitHub Actions 运行页面下载签名包及 SHA-256，无需先创建 Release。

## 已确认的配置

- GitHub Environment：`fpk-release`（ID `29680155899`）。
- 环境机密：`FNPACK_CERT_B64` 和 `FNPACK_KEY_B64`，均已配置。
- 自动触发分支：`main`；保留 `workflow_dispatch`。
- 继续使用现有的固定上游版本、校验值及 fnpack 1.3.3。

## 方案比较

1. **Actions Artifact（建议）**：每次 main 推送生成独立下载，支持手动运行，适合安装测试；产物有保留期限。
2. **GitHub Release**：适合长期保存正式版本，需要版本标签和发行操作；仓库已有该入口。

用户已选择 main 自动构建并保留手动入口。采用 Artifact，保留既有 Release 流程。

## 具体行为

- 将现有试签工作流改为 `Build signed FPK`，默认总是上传通过验证的签名包。
- 仅允许 main 的 push 或手动运行触发签名，不向拉取请求提供签名机密。
- 签名任务先运行现有测试；复用现有构建脚本，检查包内客户端、版权声明、签名记录及 SHA-256。
- 签名材料仅在临时目录解码，结束时清理；不上传私钥、证书输入文件或原始签名日志。
- Artifact 只上传明确列出的 `.fpk` 和 `.fpk.sha256`，按运行编号命名，保留 30 天；运行摘要提供下载链接。
- Actions 下载不再要求预先放置 `release-source.lock.json` 和经人工审查的源码归档。这是相对于当前试签下载入口的行为调整，避免缺少归档导致无法下载。
- 既有正式 Release 的源码检查和上传流程保持原样。README 区分 Actions 测试包下载和正式版本发布，并说明公开分发时的源码义务。

## 验证及边界

- 运行现有 Python 测试，检查工作流 YAML、内嵌 Bash 语法和 Git diff。
- 用模拟构建验证成功时只准备两项下载文件，签名失败时不会上传。
- 本地检查不等同于真实 GitHub 签名运行或 fnOS 安装验证。工作流合入 main 后才能验证 push 触发和实际下载。
- 不创建 Release，不在本任务中操作 NAS。
