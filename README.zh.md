# 🩺 repo-doctor

**轻量级开源仓库自动化健康诊断工具集。**

repo-doctor 帮助个人维护者自动处理开源仓库最费时的三个痛点：**Issue 分类回复**、**PR 描述审查** 和 **文档同步检查**。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

## 为什么做这个项目

作为一个独立开源维护者，我每周都要花几个小时做三件重复的事：

1. **Issue 分类** — 阅读每一条新 Issue，手动判断分类，写"感谢反馈，能提供更多细节吗？"之类的回复。
2. **审查 PR 描述** — 收到的 PR 有一半只有一句话，没有链接 Issue、没有测试说明、没有上下文。
3. **保持文档同步** — 合并功能后忘记更新 README，一个月后用户反馈找不到怎么用。

我想要一个轻量级的、基于 GitHub Actions 的解决方案。不需要额外平台，不需要 SaaS 订阅——只用 Python 脚本和 OpenAI API。这就是 **repo-doctor**。

## 功能

### 🏷️ Issue 分类（`issue-triage.yml`）
- 自动将新 Issue 分类为 `bug`、`feature`、`question`、`documentation` 或 `other`
- 自动打标签
- 自动发布首次回复（仅当 Issue 还没有任何评论时）

### 📝 PR 审查（`pr-doctor.yml`）
- 检查 PR 描述是否超过 50 字符
- 检测是否缺少 Issue 链接（`fixes/closes/resolves #NNN`）
- 检查是否包含测试说明
- 如果描述太短，Codex 会读取 diff 并**自动生成 PR 摘要**

### 📄 文档守卫（`doc-guard.yml`）
- 检测代码文件有变动但文档文件没有变动的情况
- 自动在 PR 下评论提醒更新文档
- 覆盖 Python、JavaScript、TypeScript、Go、Rust、Java、C/C++ 等语言

## 快速开始

### 1. 配置 Secrets

在 GitHub 仓库的 **Settings → Secrets and variables → Actions** 中添加：

| Secret | 说明 |
|--------|------|
| `OPENAI_API_KEY` | 你的 OpenAI API Key |

可选变量：

| Variable | 默认值 | 说明 |
|----------|--------|------|
| `CODEX_MODEL` | `codex-latest` | 覆盖默认的 Codex 模型 |

### 2. 复制工作流

将 `.github/workflows/` 目录下的三个 YAML 文件复制到你仓库的 `.github/workflows/` 目录中。

### 3. 本地运行

```bash
# Issue 分类
python scripts/triage.py 42

# PR 审查
python scripts/pr_lint.py 12

# 文档同步检查
python scripts/doc_check.py 12
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 运行时 | Python 3.11+ |
| GitHub API | [PyGithub](https://github.com/PyGithub/PyGithub) |
| AI | [OpenAI Codex API](https://platform.openai.com/docs) (Chat Completions) |
| CI/CD | GitHub Actions |
| 测试 | pytest + unittest.mock |
| 代码检查 | ruff, black |

## 开源协议

MIT © [DDDQiuYu](https://github.com/DDDQiuyu)
