# Signed Actions Artifact Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** main 推送和手动运行均可构建并下载签名 FPK。

**Architecture:** 修改现有试签工作流，复用已有构建和签名检查，始终上传两项明确列出的产物。正式 Release 的源码检查保持原样。

**Tech Stack:** GitHub Actions YAML、Bash、Python unittest。

**Spec:** `docs/superpowers/specs/2026-12-05-signed-actions-artifact-design.md`

## Global Constraints

- 环境 `fpk-release`；机密 `FNPACK_CERT_B64`、`FNPACK_KEY_B64`。
- 仅 main 的 push 和 workflow_dispatch 可签名；Artifact 保留 30 天。
- 私钥、证书输入和原始签名日志不上传；临时目录退出时清理。
- 使用项目内 worktree 和 `feature/signed-fpk-artifacts` 分支。

## Review Focus

- 手动选择其他分支时签名任务被跳过。
- 缺失或错误的 Base64 输入导致失败，且没有可上传产物。
- 构建失败时原始签名日志不进入 Actions 日志。
- SHA-256 校验失败时不准备下载文件。
- Artifact 路径不能包含签名材料或原始日志。

### Task 1: 自动签名与下载

**Files:** 修改 `.github/workflows/sign-fpk-test.yml`、`README.md`；为本地工作区忽略 `.worktrees/`。

**Interfaces:** 使用 `python3 -m scripts.ci build --diagnose-signature --output PATH --key KEY --cert CERT`，生成 FPK 和 SHA-256；上传步骤暴露 `artifact-url` 到摘要。

- [x] 修改前在临时验证脚本中检查工作流是否可在 main push 后自动上传，确认现有工作流不满足目标。
- [x] 添加 main push、无参数手动触发、并发分组和现有测试；保留 main 分支检查及签名清理逻辑。
- [x] 删除可选下载和源码暂存步骤；始终准备并上传两个签名产物，保留 30 天，摘要提供链接。
- [x] 更新 README 的运行、下载和源码说明。
- [x] 运行完整 unittest、YAML/嵌入 Bash 检查，以及缺失机密、非法 Base64、构建失败、错误校验值、成功构建的隔离模拟。
- [x] 运行 `git diff --check`，独立审查最终差异。保留可审查的本地修改，提交或推送按用户后续授权处理。

## 执行记录

- 设计已由用户确认；当前会话直接实施。
- 原始基线：17 tests，16 passed，1 skipped（缺少可选 fnpack）。
- 本任务只改工作流配置和说明，使用临时集成验证，不增加镜像实现的永久测试。

- 验证结果：17 项单测，16 通过、1 可选 fnpack 测试跳过；YAML 和全部内嵌 Bash 语法通过；6 种隔离模拟（缺失私钥、非法 Base64、空证书、构建失败、校验失败、成功）通过；摘要链接验证通过。
- 独立审查无待修复问题。真实 GitHub 签名运行留待 main 集成后验证。
