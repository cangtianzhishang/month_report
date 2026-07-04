# 月报论文阅读 Skill Suite

这是一个面向 Codex 本地 skills 的论文月报工作流套件，用来把多篇学术论文 PDF 处理成中文论文阅读月报。它不是单个 prompt，而是一组可安装、可检查、可恢复、可脚本化组装的 skills。

核心流程：

- 单篇论文 PDF 生成高效阅读 HTML、必要图表素材和 `monthly-brief.md`。
- 总控流程对阅读 HTML、月报简表、文章总结输入、单篇文章总结加入模型语义审查，避免只有格式合格但内容空泛。
- 阅读 HTML 生成单篇论文月报式文章总结 `article-summary.md`。
- 多篇 `monthly-brief.md` 提炼月报开头的“本月学习总结”。
- 多篇 `article-summary.md` 按 manifest 顺序确定性拼接。
- 最终组装 `monthly-report.md`。
- 安装后和每次月报开跑前做环境检查，提前暴露 Python、依赖、编码、路径和 skill 安装问题。

## 目录结构

```text
monthly-paper-report-skills/
  AGENTS.md
  README.md
  setup.ps1
  install.py
  doctor.py
  doctor.ps1
  requirements.txt
  examples/
    monthly-report-manifest.example.yaml
  skills/
    paper-pdf-to-html/
    paper-html-to-article-summary/
    monthly-paper-learning-summary/
    monthly-paper-article-assembler/
    monthly-report-assembler/
    monthly-paper-report/
```

六个 skills 的职责：

- `paper-pdf-to-html`：单篇 PDF -> 阅读 HTML、图表素材、`monthly-brief.md`。
- `paper-html-to-article-summary`：阅读 HTML -> 单篇论文月报式总结 `article-summary.md`。
- `monthly-paper-learning-summary`：多篇 `monthly-brief.md` -> 月报开头“本月学习总结”。
- `monthly-paper-article-assembler`：按 manifest 顺序拼接多篇 `article-summary.md`。
- `monthly-report-assembler`：组装最终 `monthly-report.md`。
- `monthly-paper-report`：总控 skill，负责 manifest、状态检查、语义审查门、断点续跑、串行/并行边界和全流程调度。

## 推荐安装方式：零 Python 入口

如果用户只安装了 Codex，其他环境完全不确定，优先运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

`setup.ps1` 不依赖 Python。它用 PowerShell 完成自举：

1. 查找可用 Python 3.10+。
2. 查找顺序包括 `CODEX_PYTHON`、`python`、`py -3`、Codex Desktop bundled Python、常见 Windows Python 安装目录。
3. 如果没有找到 Python，并且没有指定 `-SkipWinget`，尝试用 `winget` 安装 `Python.Python.3.12`。
4. 确认 `pip` 可用；必要时尝试 `ensurepip`。
5. 调用 `install.py --install-deps` 安装 Python 依赖并复制六个 skills。
6. 自动运行安装后 doctor，并写出 `doctor-report.md`。

安装完成的最低通过条件是：

```text
Errors: 0
```

理想状态是：

```text
Errors: 0
Warnings: 0
```

可选参数：

```powershell
# 指定 Codex home
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -CodexHome "C:\path\to\.codex"

# 只演练安装动作，不复制、不安装依赖
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -DryRun

# 不允许自动调用 winget 安装 Python
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -SkipWinget

# 只安装 skills，不安装 Python 包依赖
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -SkipDeps
```

硬边界：如果机器没有 Python，且没有 Codex bundled Python、没有 `winget`、没有网络或没有安装权限，脚本无法凭空制造运行时。此时必须先手动安装 Python 3.10+，再重新运行 `setup.ps1`。

## 手动安装方式

如果已经确认 Python 3.10+ 和 pip 可用，也可以直接运行：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python install.py --install-deps
```

如果 Codex home 不是默认的 `~/.codex`：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python install.py --codex-home <path-to-codex-home> --install-deps
```

`install.py` 会执行三件事：

1. 用当前 Python 安装 `requirements.txt` 中的依赖。
2. 把 `skills/` 下的六个 skills 复制到 Codex skills 目录。
3. 自动运行安装后环境扫描，并写出 `doctor-report.md`。

Python 依赖：

```text
PyYAML>=6.0
pypdf>=4.0
PyMuPDF>=1.24
```

依赖用途：

- `PyYAML`：读取 YAML manifest。
- `pypdf`：抽取 PDF 页文本、元数据和图表 caption 候选。
- `PyMuPDF`：渲染 PDF 页面、裁剪图表。

## 环境检查

只检查环境，不安装：

```powershell
powershell -ExecutionPolicy Bypass -File .\doctor.ps1
```

如果 Python 已经明确可用：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python doctor.py
```

安装后严格检查：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python doctor.py --after-install --strict
```

doctor 会检查：

- Python 是否存在且版本 >= 3.10。
- pip 是否可用。
- `PyYAML`、`pypdf`、`PyMuPDF` 是否安装。
- 发布包里的关键文件是否完整，包括 `setup.ps1`、`install.py`、`doctor.py` 和六个 skill。
- Codex skills 目录是否存在。
- 六个 skills 是否已经安装进 Codex。
- Windows 输出编码是否可能导致控制台乱码。

注意：PowerShell 控制台显示中文乱码，不一定代表文件损坏。以 doctor/preflight 结果和 UTF-8 文件读取为准。建议在运行工作流命令前设置：

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

## 基本使用

建议每个月报使用单独工作区：

```text
my-monthly-report/
  pdfs/
    paper-a.pdf
    paper-b.pdf
  monthly-report-manifest.yaml
```

在 Codex 中打开该工作区后，可以直接说：

```text
Use monthly-paper-report to build this month's paper report from the PDFs in this folder. Do not use parallel workers.
```

如果已有 manifest：

```text
Use monthly-paper-report to resume this monthly report from monthly-report-manifest.yaml.
```

最终主要输出：

```text
monthly-report.md
```

常见中间产物：

```text
papers/<paper-id>/
  index.html
  reading-review.md
  monthly-brief.md
  monthly-brief-review.md
  article-summary-input.md
  article-summary-input-review.md
  article-summary.md
  article-summary-review.md
  status.json

monthly-briefs-index.md
monthly-learning-summary.md
monthly-paper-articles.md
global-status.json
environment-check.md
```

## Manifest 示例

推荐文件名：

```text
monthly-report-manifest.yaml
```

最小示例：

```yaml
month: 2026-05
report_title: 2026-05 paper reading monthly report
paper_count: 1
signature_date: 2026-05-31
mode: resume
parallel_papers: 1
strict_validation: true
overwrite: false

paths:
  papers_dir: papers
  monthly_briefs_index: monthly-briefs-index.md
  monthly_learning_summary: monthly-learning-summary.md
  monthly_paper_articles: monthly-paper-articles.md
  monthly_report: monthly-report.md
  next_month_plan: next-month-plan.md

papers:
  - id: example-paper-2026
    title: Example Paper Title
    pdf: ./pdfs/example-paper.pdf
    work_dir: papers/example-paper-2026
```

相对路径以 manifest 所在目录为基准。

## 并行与断点续跑

总控 skill 支持按论文粒度并行，但第一次使用建议串行运行。

并行规则：

- 只允许并行处理单篇论文阶段。
- 每个 worker 只能写自己的 `work_dir`。
- `monthly-report-manifest.yaml`、`global-status.json`、`monthly-report.md` 等全局文件必须串行处理。
- 月度总结、文章拼接、最终月报组装始终串行。

断点续跑依赖每篇论文目录里的 `status.json` 和总控检查脚本。中途失败后，重新调用 `monthly-paper-report`，它会优先检查已有产物并从缺失阶段继续。

## 发布前检查

提交到 GitHub 前至少执行：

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

运行时把占位符替换成发布者本机用户名、项目绝对路径片段和本机 runtime 缓存目录名。`setup.ps1` 和 `doctor.ps1` 中基于 `$HOME` 搜索 Codex bundled Python 的逻辑不是本机绑定路径。

`reports/`、`doctor-report.md`、`environment-check.md` 是本地生成物，不应提交。

## 常见问题

### 找到了错误的 Python

Windows 中 `python` 可能指向旧软件自带运行时，例如 OPNET。优先使用：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

它会跳过低版本或异常 Python，并继续寻找 Python 3.10+。

### 没有 Python

运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

如果本机有 `winget`，脚本会尝试安装 Python 3.12。若 `winget` 不存在或安装失败，需要手动安装 Python 3.10+ 后重试。

### pip 安装依赖失败

确认使用的是同一个 Python：

```powershell
python -m pip install -r requirements.txt
python doctor.py --after-install
```

如果 `setup.ps1` 找到的是 Codex bundled Python，依赖也会装进那个 Python 环境。

### Codex 找不到 skill

运行：

```powershell
$env:PYTHONIOENCODING = "utf-8"
python doctor.py --after-install
```

重点看 `codex_home` 和 `skills_root` 是否是当前 Codex 实际读取的位置。必要时重新安装：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -CodexHome "C:\path\to\.codex"
```
