# Agent Instructions

本仓库是 Codex 本地 skill 套件，用于把学术论文 PDF 处理成中文论文阅读月报。Agent 进入本仓库后，应优先完成环境诊断和安装验证，再处理论文任务。

## 基本原则

- 不要硬编码本机用户名、绝对路径或 Codex 缓存路径。
- 所有文本文件按 UTF-8 读写。
- Windows 下不要用 PowerShell 管道、here-string 或 shell 重定向传递大段中文内容。
- 依赖必须安装到运行 skill 脚本的同一个 Python 环境中。
- `reports/`、`doctor-report.md`、`environment-check.md` 是本地生成物，不应提交到仓库。
- 确定性操作优先使用脚本；论文理解、总结写作、语义审查和内容修复步骤才使用模型。

## 首次安装策略

当 Python、pip 或依赖状态不确定时，先运行零 Python 自举入口：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

`setup.ps1` 会用纯 PowerShell 查找 Python 3.10+。查找顺序包括：

- `CODEX_PYTHON`
- `python`
- `py -3`
- Codex Desktop bundled Python
- 常见 Windows Python 安装目录

如果没有找到 Python，且未指定 `-SkipWinget`，脚本会尝试通过 `winget` 安装 `Python.Python.3.12`，然后继续安装依赖、复制六个 skills、运行安装后 doctor。

如果执行环境需要用户批准网络安装或系统安装操作，先请求批准；不要绕过权限限制。若 `winget` 不可用或安装失败，明确要求用户手动安装 Python 3.10+ 后重试。

## 只做诊断

不安装任何内容，只检查当前环境：

```powershell
powershell -ExecutionPolicy Bypass -File .\doctor.ps1
```

如果 Python 已经确认可用，也可以运行：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python doctor.py
```

安装完成条件：

```text
Errors: 0
```

理想条件：

```text
Warnings: 0
```

## 手动安装

如果 Python 3.10+ 和 pip 已确认可用：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python install.py --install-deps
```

如果 Codex home 不在默认位置：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python install.py --codex-home <path-to-codex-home> --install-deps
```

安装脚本会复制六个 skills，并自动运行安装后 doctor 扫描。

## 月报任务前检查

处理具体月报工作区前，应运行总控 preflight：

```powershell
$env:PYTHONIOENCODING = "utf-8"
$skillsRoot = Join-Path $HOME ".codex\skills"
$skillRoot = Join-Path $skillsRoot "monthly-paper-report"
& python (Join-Path $skillRoot "scripts\check_environment.py") `
  --root . `
  --write-report environment-check.md
```

如果使用非默认 Codex home，改用实际 skills root。preflight 有错误时停止，不要进入内容生成阶段。

## 正常工作流

用户要求从 PDF 生成月报时：

1. 确认安装后 doctor 通过。
2. 在月报工作区运行 preflight。
3. 若无 manifest，使用 `monthly-paper-report/scripts/create_manifest_from_folder.py` 创建。
4. 使用 `monthly-paper-report/scripts/inspect_monthly_report_state.py` 检查状态。
5. 对每篇未完成论文依次运行：
   - `paper-pdf-to-html`
   - 阅读 HTML 语义审查，写出 `reading-review.md`
   - 月报简表语义审查或修复，写出 `monthly-brief-review.md`
   - 文章总结输入材料审查或修复，写出 `article-summary-input-review.md`
   - `paper-html-to-article-summary`
   - 单篇文章总结语义审查，写出 `article-summary-review.md`
   - `monthly-paper-report/scripts/update_paper_status.py`
6. 所有论文为 `paper_done` 后，串行运行：
   - `monthly-paper-learning-summary/scripts/collect_monthly_briefs.py`
   - `monthly-paper-learning-summary`
   - `monthly-paper-article-assembler/scripts/assemble_articles.py`
   - `monthly-report-assembler/scripts/assemble_report.py`
7. 最终状态应为 `monthly_report_ready`。

## 并行规则

- 只允许并行处理单篇论文阶段。
- 每个 worker 只能写自己的 `work_dir`。
- 不要让 worker 修改 manifest、global status 或最终月报。
- 月度总结、文章拼接、最终组装必须串行。

## 发布前检查

发布或提交前至少执行：

```powershell
$env:PYTHONIOENCODING = "utf-8"
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -DryRun
python doctor.py --after-install --strict
python install.py --dry-run --skip-doctor
```

检查源文件中没有本机路径：

```powershell
rg -n "<your-user-name>|<your-project-absolute-path>|<your-runtime-cache-folder>" . -g "!reports/**"
```

把占位符替换成当前发布者机器上的实际片段。`$HOME` 下的通用 Codex runtime 搜索逻辑可以保留，不属于本机硬编码。

如需验证完整链路，用一篇短 PDF 跑到：

```text
monthly_report_ready
```
