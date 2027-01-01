# NZey Local Agent

## 语言 / Language

**[简体中文](#中文版) · [English](#english-version)**

> 中文版在上，English version below.

---

## 中文版

**无审查轻量本地智能体**，在你自己的设备上运行。
它有两个无审查模型配置：轻量默认的
**Qwen3-4B-Instruct-2507-heretic**，以及推理更强的
**DeepSeek-R1-0528-Qwen3-8B-heretic**（另有适合手机的
DeepSeek lite 小配置）。模型使用 GGUF `Q4_K_M` 格式，
由 **llama.cpp** 提供推理服务，上层是一个小巧的 Python 工具循环。

不需要云账号，也不需要 API 密钥。模型文件下载一次之后，
聊天和本地工具都可以离线运行。内置工具中只有抓取网页需要网络，
而且执行前会先征求你的同意。

> 状态：早期开发中，欢迎 Beta 测试者。功能可能还有粗糙之处，
> 重要文件请提前备份。

## 无审查模型

是的，本项目**默认就是无审查的**。默认模型是
Qwen3-4B-Instruct-2507 的 heretic（去审查）版本，
与基础模型相比，拒绝行为大幅减少。这正是本项目的核心：
一个完全在你设备上运行、没有常规内容拒绝的本地智能体。

无审查不等于永远正确或毫无限制。模型仍可能偶尔拒绝、
产生幻觉，或输出错误、冒犯的内容。工具审批和工作区沙箱
仍然有效，你需要对自己运行和发布的内容负责。
模型服务请保持在 `127.0.0.1`，不要暴露到互联网。

## 模型配置

| 配置 | 模型 | 文件 | 内存参考 | 适合 |
| --- | --- | --- | --- | --- |
| `qwen`（默认） | Qwen3-4B-Instruct-2507-heretic | 约 2.5 GB | 8 GB | 快速工具循环、手机、8 GB 笔记本 |
| `deepseek` | DeepSeek-R1-0528-Qwen3-8B-heretic | 约 5.0 GB | 12 GB 舒适 | 更强推理、更难的任务 |
| `deepseek-lite` | DeepSeek-R1-Distill-Qwen-1.5B-heretic | 约 1.0 GB | 4-6 GB | 手机和低内存设备，回答较弱 |

三个配置都是无审查 heretic 版本。Qwen 直接回答、没有长推理，
所以工具步骤快。DeepSeek 会先在 `<think>` 块中推理；
智能体会把这些块从可见回答和会话中去掉，
但每一步更慢、占用内存更多。

DeepSeek 版本：

```bash
# 终端 1：DeepSeek 模型服务（首次运行下载约 5.0 GB）
python3 -m nzey_agent serve --profile deepseek

# 终端 2：使用 DeepSeek 配置的智能体
python3 -m nzey_agent doctor --profile deepseek
python3 -m nzey_agent chat --profile deepseek
```

Windows 和 Android Termux 请使用 `python`，不要用 `python3`。
在 Android 上，完整 DeepSeek 配置很重：请使用
`--profile deepseek-lite`；只有内存充足的手机才尝试
`serve --profile deepseek --ctx 4096`。发热和步骤缓慢是正常现象。

## 为什么选这个模型

- 40 亿参数，非思考型指令微调，面向指令遵循和工具调用优化，
  智能体的每一步都比较快。
- 无审查 heretic 版本，拒绝行为大幅减少。
- `Q4_K_M` GGUF 文件约 2.5 GB，普通笔记本和手机都能装下。
- 原生上下文 256K，但实际使用建议 8K-16K。
- 基础模型为 Apache-2.0 许可。模型权重单独下载，
  不存放在本仓库中。

默认模型来源：
`bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF:Q4_K_M`

## 工作原理

```text
你
 |
 v
NZey Local Agent（Python，仅用标准库）
 |  chat-completions 请求 + 工具定义
 v
llama-server（llama.cpp，127.0.0.1:8080）
 |
 v
Qwen3-4B-Instruct-2507-heretic Q4_K_M（GGUF 本地文件）

工具结果会返回给模型，直到任务完成或达到步数上限。
```

智能体循环支持原生工具调用，也能解析 Qwen 风格的
`<tool_call>{...}</tool_call>` 文本输出作为兜底，
因为不同 GGUF 构建的聊天模板并不完全一致。

## 功能

- 交互式聊天和一次性任务模式
- Qwen、DeepSeek 和 DeepSeek lite 三种无审查模型配置
- DeepSeek 的 `<think>` 推理块会从回答和会话中去掉
- 沙箱文件工具：列出、读取、写入、编辑、搜索
- 带审批和超时的 Shell 命令工具
- 带审批的网页抓取
- 计算器和本地时间工具
- 审批模式：先询问（默认）、自动、只读
- 会话保存与恢复
- 通过 `SYSTEM.md` 自定义系统提示词
- 可信本地插件，可添加自己的工具
- `doctor` 命令检查本地环境
- `serve` 命令自动拼好正确的 llama-server 命令
- Python 依赖为零，仅用标准库

## 系统要求

| 项目 | 最低 | 舒适 |
| --- | --- | --- |
| 内存 | 8 GB | 12-16 GB |
| 可用存储 | 4 GB | 8 GB |
| Python | 3.10 | 3.12 |
| CPU | 64 位，4 核 | 8 核或带 GPU |
| GPU | 不需要 | NVIDIA、AMD、Intel 或 Apple Silicon |

Android 需要 64 位手机，内存至少 8 GB。长时间运行模型会让手机发热。

## 快速开始

需要两个终端：一个运行模型服务，一个运行智能体。

```bash
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent

# 终端 1：启动模型服务，首次运行会下载约 2.5 GB 模型文件
python3 -m nzey_agent serve

# 终端 2：检查环境，然后开始聊天
python3 -m nzey_agent doctor
python3 -m nzey_agent chat
```

Windows 和 Android Termux 请使用 `python`，不要用 `python3`。

一次性任务：

```bash
python3 -m nzey_agent "列出这里的文件，并总结这个项目"
python3 -m nzey_agent run --read-only "搜索 TODO 并逐个说明"
```

## 在 Windows 上安装

要求：Windows 10 或 11，64 位。

方式 A：安装脚本。先查看脚本内容，再在 PowerShell 中运行：

```powershell
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

方式 B：在 PowerShell 中手动安装：

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install llama.cpp
```

关闭并重新打开 PowerShell，让新命令进入 `PATH`，然后：

```powershell
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python -m nzey_agent doctor

# 终端 1
python -m nzey_agent serve

# 终端 2
python -m nzey_agent chat
```

GPU 说明：winget 版本在很多 GPU 上可以使用 Vulkan。可以尝试
`python -m nzey_agent serve --gpu-layers 99`。如果更慢或崩溃，
就去掉这个参数回到 CPU 模式。NVIDIA CUDA 版本可从 llama.cpp
发布页面下载对应构建，并把 `llama-server.exe` 放进 `PATH`。

## 在 macOS 上安装

要求：Apple Silicon 或 Intel 芯片的 Mac。Apple Silicon 通过
llama.cpp 使用 Metal 加速；Intel Mac 使用 CPU。

```bash
# 如未安装 Homebrew，先从 https://brew.sh 安装
brew install git python@3.12 llama.cpp

git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python3 --version
python3 -m nzey_agent doctor
```

如果 `python3 --version` 显示低于 3.10，下面所有命令请改用
`python3.12`。

```bash
# 终端 1
python3 -m nzey_agent serve --gpu-layers 99

# 终端 2
python3 -m nzey_agent chat
```

也可以在克隆好的文件夹中运行安装脚本：

```bash
sh scripts/install.sh
```

## 在 Linux 上安装

用你的包管理器安装 Git 和 Python，例如：

```bash
# Debian / Ubuntu
sudo apt update
sudo apt install -y git python3

# Fedora
sudo dnf install -y git python3

# Arch
sudo pacman -S git python
```

用以下任意方式安装 llama.cpp：

```bash
# Linux 上的 Homebrew
brew install llama.cpp

# 官方安装脚本
curl -LsSf https://llama.app/install.sh | sh
```

其他方式：从 https://github.com/ggml-org/llama.cpp/releases
下载发布构建、使用 Docker（见下文），或用 CMake 从源码构建。
NVIDIA、AMD、Intel GPU 请选对应的 CUDA、ROCm、Vulkan 或 SYCL 构建。

然后：

```bash
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python3 -m nzey_agent doctor

# 终端 1
python3 -m nzey_agent serve

# 终端 2
python3 -m nzey_agent chat
```

仅用 Docker 运行模型服务：

```bash
docker run --rm \
  -p 127.0.0.1:8080:8080 \
  -v nzey-llama-cache:/root/.cache \
  ghcr.io/ggml-org/llama.cpp:server \
  -hf bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF:Q4_K_M \
  -c 16384 --jinja --host 0.0.0.0 --port 8080 --alias qwen3-4b-heretic
```

端口只发布在 `127.0.0.1` 上，请保持这个设置。

可选 systemd 用户服务：把
`examples/systemd/nzey-model.service` 复制到
`~/.config/systemd/user/`，按需修改工作目录，然后：

```bash
systemctl --user daemon-reload
systemctl --user enable --now nzey-model.service
systemctl --user status nzey-model.service
```

## 在 Android 上安装

有两种方式。Termux 提供带工具的完整智能体；
PocketPal 只有聊天功能，没有文件和 Shell 工具。

### Android 方式 1：Termux，完整智能体

1. 从 F-Droid 或 Termux 的 GitHub 发布页面安装 Termux。
   Google Play 版本已过时，不要使用。
2. 打开 Termux 并运行：

```bash
pkg update && pkg upgrade -y
pkg install -y git python llama-cpp
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python -m nzey_agent doctor
```

克隆之后也可以运行 `sh scripts/install-termux.sh`。

3. 在第一个 Termux 会话中启动模型。手机上建议用更小的上下文：

```bash
termux-wake-lock
python -m nzey_agent serve --ctx 8192
```

4. 从左边缘滑动打开第二个会话，然后：

```bash
cd NZey-Local-Agent
python -m nzey_agent chat
```

手机使用提示：

- 让 Termux 保持在前台，并关闭它的电池优化，
  否则 Android 可能杀掉模型服务。
- 长时间任务请插电。发热和耗电是正常现象。
- 如果应用被杀或回答中断，把上下文降到 `--ctx 4096`，
  并关闭其他大型应用。
- 文件工具默认只在克隆文件夹内工作。只有在理解存储权限后
  才使用 `termux-setup-storage`，并把 `--workspace` 指向
  你愿意让工具编辑的文件夹。
- Android 上的 GPU 后端仍是实验性的，先用 CPU。

### Android 方式 2：PocketPal，仅聊天

1. 从 Google Play 安装 PocketPal。
2. 打开 Models，点 `+`，选择 Add from Hugging Face。
3. 添加 `bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF`。
4. 在 Wi-Fi 下下载 `Q4_K_M` 文件（约 2.5 GB）。
5. 用 4096 或 8192 上下文加载，然后开始聊天。

这种方式没有智能体工具，是在手机上离线试用模型的最简单方法。

## 使用智能体

交互命令：

| 命令 | 含义 |
| --- | --- |
| `/help` | 显示命令 |
| `/tools` | 列出工具 |
| `/clear` | 开始新会话 |
| `/model` | 显示模型和服务设置 |
| `/exit` | 退出 |

任务示例：

```text
列出这个文件夹里的文件，并说明这个项目是做什么的。
读取 README.md，把简短总结写到 summary.txt。
在代码中搜索 "timeout"，说明它用在哪里。
运行测试，并修复第一个失败。
抓取 https://example.com 并总结这个页面。
```

常用参数：

```bash
# 更安全的探索：不写入、不执行 Shell 命令
python3 -m nzey_agent run --read-only "讲解这个代码库"

# 不询问直接批准所有工具调用（谨慎使用）
python3 -m nzey_agent run --yes "创建 notes.txt，写上今天的计划"

# 在其他文件夹中工作
python3 -m nzey_agent chat --workspace ~/projects/my-app

# 恢复已保存的会话
python3 -m nzey_agent chat --resume

# 给长任务更多工具步数
python3 -m nzey_agent run --max-steps 40 "重构解析器并运行测试"
```

会话保存在工作区内的 `.nzey-agent/session.json`。
删除该文件即可忘记会话，也可以使用 `--no-save`。

## 工具列表

| 工具 | 作用 | 先询问 |
| --- | --- | --- |
| `list_files` | 列出工作区文件 | 否 |
| `read_file` | 带行号读取文本文件 | 否 |
| `search_text` | 用正则表达式搜索文本 | 否 |
| `calculator` | 安全算术计算 | 否 |
| `current_time` | 本地日期和时间 | 否 |
| `write_file` | 创建或覆盖文件 | 是 |
| `edit_file` | 替换文件中的确切文本 | 是 |
| `run_command` | 在工作区运行 Shell 命令 | 是 |
| `web_fetch` | 把公开网页抓取为文本 | 是 |

文件工具被限制在工作区内。Shell 工具不是沙箱：
你批准的命令会以你的用户权限运行。批准前请仔细阅读每条命令。

## 配置

把 `config.example.json` 复制为 `config.json` 后编辑，
或使用环境变量和命令行参数。优先级：参数 > 环境变量 >
`config.json` > 默认值。

| 设置 | 参数 | 环境变量 | 默认值 |
| --- | --- | --- | --- |
| 模型配置 | `--profile` | `NZEY_AGENT_PROFILE` | `qwen` |
| 服务地址 | `--base-url` | `NZEY_AGENT_BASE_URL` | `http://127.0.0.1:8080/v1` |
| 模型名称 | `--model` | `NZEY_AGENT_MODEL` | `qwen3-4b-heretic` |
| 工作区 | `--workspace` | `NZEY_AGENT_WORKSPACE` | `.` |
| 温度 | `--temperature` | `NZEY_AGENT_TEMPERATURE` | `0.3` |
| 最大输出 token | `--max-tokens` | `NZEY_AGENT_MAX_TOKENS` | `1024` |
| 最大工具步数 | `--max-steps` | `NZEY_AGENT_MAX_STEPS` | `20` |
| 审批模式 | `--approval` | `NZEY_AGENT_APPROVAL` | `ask` |

自定义系统提示词：在工作区创建 `SYSTEM.md`，
其内容会替换默认提示词。

插件：插件是带 `register(registry)` 函数的本地 Python 文件。
见 `examples/custom_tool.py`。

```bash
python3 -m nzey_agent chat --plugin examples/custom_tool.py
```

插件代码以你的权限运行。只加载你自己写的或仔细读过的插件。

## 模型与性能调优

同一模型系列的量化选择：

| 量化 | 约大小 | 用途 |
| --- | --- | --- |
| `IQ4_XS` | 2.27 GB | 内存最低，质量略降 |
| `Q4_K_M` | 2.50 GB | 默认，平衡最佳 |
| `Q5_K_M` | 2.89 GB | 质量更好，12 GB 以上内存 |
| `Q6_K` | 3.31 GB | 质量更高，16 GB 内存 |
| `Q8_0` | 4.28 GB | 接近无损，通常没必要 |

```bash
python3 -m nzey_agent serve --quant Q5_K_M
python3 -m nzey_agent serve --quant IQ4_XS --ctx 8192
```

上下文大小指南：

| 上下文 | 用途 |
| --- | --- |
| 4096 | 内存紧张的手机，短聊天 |
| 8192 | 手机和 8 GB 笔记本 |
| 16384 | 笔记本和台式机默认值 |
| 32768 | 16 GB 以上内存，更长文件和任务 |

其他调优：

- `--gpu-layers 99` 把模型卸载到支持的 GPU。
- `--threads N` 设置 CPU 线程数。先用默认值；
  线程太多反而可能更慢。
- `--model-file 路径/模型.gguf` 使用你自己下载的模型文件，
  不再从 Hugging Face 获取。
- 温度 0.2-0.4 能让工具调用更稳定。温度更高更有创意，
  但智能体可靠性更差。
- 40 亿参数模型快而轻，但仍会出错。
  重要输出、代码和命令请自己检查。

## 可选 Ollama 方式

推荐使用 llama.cpp。如果你在 Windows、macOS 或 Linux 上已经使用
Ollama，把 `Q4_K_M` GGUF 文件下载到本文件夹，然后：

```bash
ollama create qwen3-4b-heretic -f Modelfile
python3 -m nzey_agent chat --base-url http://127.0.0.1:11434/v1
```

不同服务的工具调用行为可能不同。如果 Ollama 下工具调用异常，
请切回 llama-server。

## 安全与隐私

- 模型服务默认只绑定 `127.0.0.1`。不要把它端口转发到互联网。
  从其他设备访问时，请使用 SSH 隧道或 Tailscale 等私有网络，
  并把该端点视为敏感服务。
- 审批模式 `ask` 是写入、Shell 命令和网页抓取的默认设置。
  `--yes` 会移除这层保护。
- `--read-only` 完全阻止写入和 Shell 命令。
- 文件内容和网页可能包含提示注入文本。系统提示词要求模型
  把它们当作数据，但小型本地模型仍可能被误导。请仔细审批。
- 无审查模型的拒绝行为大幅减少。输出可能错误、冒犯，
  或不适合直接执行。你需要对自己运行和发布的内容负责。
- 除非你抓取网页或连接远程服务，聊天记录只保存在
  工作区的会话文件中。

## 故障排查

**`llama-server was not found in PATH`**
按你的平台安装 llama.cpp，然后打开新终端。
运行 `python3 -m nzey_agent doctor` 确认。

**模型下载慢或中断**
首次 `serve` 会把约 2.5 GB 下载到 llama.cpp 缓存。
使用稳定网络并重新运行同一命令；已完成文件会被复用。

**未知架构或模型加载错误**
更新 llama.cpp。旧版本可能不支持当前 Qwen 模板或 `--jinja` 参数。

**内存不足、应用被杀或回答很慢**
降低上下文（`--ctx 8192` 或 `--ctx 4096`），尝试
`--quant IQ4_XS`，关闭大型应用；GPU 卸载崩溃时不要使用。

**端口被占用**
换一个端口，并让智能体指向它：

```bash
python3 -m nzey_agent serve --port 8081
python3 -m nzey_agent chat --base-url http://127.0.0.1:8081/v1
```

**工具调用以纯文本形式出现**
更新 llama.cpp，保留 `--jinja`（`serve` 命令会自动添加），
并降低温度。智能体也会解析 Qwen 风格文本工具调用作为兜底。

**Windows 阻止安装脚本**
先查看 `scripts\install.ps1`，再用
`powershell -ExecutionPolicy Bypass -File scripts\install.ps1`
运行。该绕过只对这一次脚本运行有效。

**Termux 在后台停止**
让 Termux 保持前台，运行 `termux-wake-lock`，
关闭 Termux 的电池优化，并降低上下文大小。

**模型只回答、从不使用工具**
用 `/clear` 开始新会话，提出具体的文件任务，
并检查 `python3 -m nzey_agent tools`。
太模糊的提示词经常只会得到小模型的普通聊天回答。

## 项目结构

```text
NZey-Local-Agent/
  nzey_agent/
    agent.py     工具循环、审批、会话、插件
    cli.py       chat、run、serve、doctor、tools 命令
    client.py    本地 chat-completions 客户端
    config.py    默认值、配置文件、环境变量、参数
    tools.py     沙箱工作区工具
  tests/         使用假模型服务的单元测试
  scripts/       Windows、macOS/Linux、Termux 安装辅助脚本
  examples/      自定义工具插件和 systemd 服务
  Modelfile      可选 Ollama 方式
  README.md      中文在上，英文在下
  README.zh-CN.md  仅中文
  README.en.md     仅英文
```

## 开发

运行测试。测试使用假的本地模型服务，不需要下载模型：

```bash
python3 -m unittest discover -s tests -v
```

贡献方向：

- 更多内置工具，并有明确的审批规则
- 更好的会话历史和搜索
- 可选本地向量嵌入，用于工作区记忆
- 小型本地网页界面
- 语音输入和输出
- 选定合适的小模型后支持视觉
- 更方便的安装打包

尽量保持核心零依赖。会修改文件、运行命令或使用网络的新工具，
默认必须先征求审批。

## 致谢与许可

- 基础模型：Qwen 团队的 Qwen/Qwen3-4B-Instruct-2507，Apache-2.0。
- 无审查（heretic）版本：p-e-w/Qwen3-4B-Instruct-2507-heretic，Apache-2.0。
- 默认 GGUF 量化：
  bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF，Apache-2.0。
- DeepSeek 基础模型：deepseek-ai/DeepSeek-R1-0528-Qwen3-8B，MIT。
  无审查 GGUF：richardyoung/DeepSeek-R1-0528-Qwen3-8B-heretic-GGUF，MIT。
- DeepSeek lite 基础模型：deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B，MIT。
  无审查 GGUF：saidutta69/DeepSeek-R1-Distill-Qwen-1.5B-heretic。
- 推理引擎：llama.cpp，MIT。

链接见 `NOTICE.md`。本仓库代码使用 MIT 许可，见 `LICENSE`。
模型权重保留其自身许可。

---

## English Version

**Uncensored lightweight local agent** that runs on your own device.
It has two uncensored model profiles: the lightweight default
**Qwen3-4B-Instruct-2507-heretic**, and the stronger reasoning
**DeepSeek-R1-0528-Qwen3-8B-heretic** (plus a small DeepSeek lite
profile for phones). Models run in GGUF `Q4_K_M` format, served by
**llama.cpp**, with a small Python tool loop on top.

No cloud account and no API key are needed. After the model file is
downloaded once, chat and local tools can run offline. Web fetching is the
only built-in tool that needs a network connection, and it asks first.

> Status: early development. Beta testers are welcome. Expect rough edges,
> and keep backups of files you care about.

## Uncensored model

Yes, this project is **uncensored by design**. The default model is the
heretic (decensored) build of Qwen3-4B-Instruct-2507, so refusal
behaviour is greatly reduced compared with the base model. That is the
whole point of this project: a local agent that answers and works
without the usual content refusals, running entirely on your device.

Uncensored does not mean always correct or unlimited. The model can
still refuse occasionally, hallucinate, or produce wrong or offensive
output. Tool approvals and the workspace sandbox still apply, and you
are responsible for what you run and publish. Keep the model server on
`127.0.0.1`; do not expose it to the internet.

## Model profiles

| Profile | Model | File | RAM guide | Best for |
| --- | --- | --- | --- | --- |
| `qwen` (default) | Qwen3-4B-Instruct-2507-heretic | ~2.5 GB | 8 GB | Fast agent tool loop, phones, 8 GB laptops |
| `deepseek` | DeepSeek-R1-0528-Qwen3-8B-heretic | ~5.0 GB | 12 GB comfortable | Stronger reasoning, harder tasks |
| `deepseek-lite` | DeepSeek-R1-Distill-Qwen-1.5B-heretic | ~1.0 GB | 4-6 GB | Phones and low-RAM devices, weaker answers |

All three profiles are uncensored heretic builds. Qwen answers directly
without long reasoning, so tool steps are fast. DeepSeek reasons first
in `<think>` blocks; the agent strips those blocks from the visible
answer and session, but each step takes longer and uses more memory.

DeepSeek version:

```bash
# Terminal 1: DeepSeek model server (first run downloads ~5.0 GB)
python3 -m nzey_agent serve --profile deepseek

# Terminal 2: agent using the DeepSeek profile
python3 -m nzey_agent doctor --profile deepseek
python3 -m nzey_agent chat --profile deepseek
```

On Windows and Android Termux, use `python` instead of `python3`.
On Android, the full DeepSeek profile is heavy: use
`--profile deepseek-lite`, or `serve --profile deepseek --ctx 4096`
only on a phone with plenty of free RAM. Expect heat and slow steps.

## Why this model

- 4B parameters, non-thinking instruct tuning, built for instruction
  following and tool use, so agent steps stay fast.
- Uncensored heretic build with greatly reduced refusal behaviour.
- `Q4_K_M` GGUF file is about 2.5 GB, so it fits modest laptops and phones.
- 256K native context, although 8K-16K is the practical setting here.
- Apache-2.0 base model. Model weights are downloaded separately and are
  not stored in this repository.

Default model source:
`bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF:Q4_K_M`

## How it works

```text
You
 |
 v
NZey Local Agent (Python, standard library only)
 |  chat-completions requests + tool definitions
 v
llama-server (llama.cpp, 127.0.0.1:8080)
 |
 v
Qwen3-4B-Instruct-2507-heretic Q4_K_M (GGUF, local file)

Tool results go back to the model until the task is done
or the step limit is reached.
```

The agent loop supports native tool calls and also understands Qwen-style
`<tool_call>{...}</tool_call>` text output as a fallback, because chat
templates vary between GGUF builds.

## Features

- Interactive chat and one-shot task mode
- Qwen, DeepSeek, and DeepSeek lite uncensored model profiles
- DeepSeek `<think>` reasoning blocks stripped from answers and sessions
- Sandboxed file tools: list, read, write, edit, search
- Shell command tool with approval and timeout
- Web page fetching with approval
- Calculator and local time tools
- Approval modes: ask first (default), auto, read-only
- Session save and resume
- Custom system prompt through `SYSTEM.md`
- Trusted local plugins for adding your own tools
- `doctor` command for checking the setup
- `serve` command that builds the correct llama-server command
- No Python dependencies beyond the standard library

## Requirements

| Item | Minimum | Comfortable |
| --- | --- | --- |
| RAM | 8 GB | 12-16 GB |
| Free storage | 4 GB | 8 GB |
| Python | 3.10 | 3.12 |
| CPU | 64-bit, 4 cores | 8 cores or a GPU |
| GPU | Not required | NVIDIA, AMD, Intel, or Apple Silicon |

On Android, use a 64-bit phone with at least 8 GB RAM. The model will make
the phone warm during long tasks.

## Quick start

You need two terminals: one for the model server, one for the agent.

```bash
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent

# Terminal 1: start the model server.
# The first run downloads the ~2.5 GB model file.
python3 -m nzey_agent serve

# Terminal 2: check the setup, then chat.
python3 -m nzey_agent doctor
python3 -m nzey_agent chat
```

On Windows and Android Termux, use `python` instead of `python3`.

One-shot task:

```bash
python3 -m nzey_agent "List the files here and summarise this project"
python3 -m nzey_agent run --read-only "Search for TODO and explain each one"
```

## Install on Windows

Requirements: Windows 10 or 11, 64-bit.

Option A, setup script. Review it first, then run in PowerShell:

```powershell
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

Option B, manual install in PowerShell:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install llama.cpp
```

Close and reopen PowerShell so the new commands are on `PATH`, then:

```powershell
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python -m nzey_agent doctor

# Terminal 1
python -m nzey_agent serve

# Terminal 2
python -m nzey_agent chat
```

GPU notes: the winget build can use Vulkan on many GPUs. Try
`python -m nzey_agent serve --gpu-layers 99`. If it is slower or crashes,
go back to CPU mode without that flag. For NVIDIA CUDA builds, download a
matching release build from the llama.cpp releases page and put
`llama-server.exe` on `PATH`.

## Install on macOS

Requirements: macOS on Apple Silicon or Intel. Apple Silicon uses Metal
acceleration through llama.cpp; Intel Macs run on CPU.

```bash
# Install Homebrew first if needed: https://brew.sh
brew install git python@3.12 llama.cpp

git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python3 --version
python3 -m nzey_agent doctor
```

If `python3 --version` shows less than 3.10, use `python3.12` in every
command below.

```bash
# Terminal 1
python3 -m nzey_agent serve --gpu-layers 99

# Terminal 2
python3 -m nzey_agent chat
```

Or run the setup script from the cloned folder:

```bash
sh scripts/install.sh
```

## Install on Linux

Install Git and Python with your package manager. Examples:

```bash
# Debian / Ubuntu
sudo apt update
sudo apt install -y git python3

# Fedora
sudo dnf install -y git python3

# Arch
sudo pacman -S git python
```

Install llama.cpp with one of these routes:

```bash
# Homebrew on Linux
brew install llama.cpp

# Official installer
curl -LsSf https://llama.app/install.sh | sh
```

Other routes: a release build from
https://github.com/ggml-org/llama.cpp/releases, Docker (below), or building
from source with CMake. For NVIDIA, AMD, or Intel GPUs, pick the matching
CUDA, ROCm, Vulkan, or SYCL build.

Then:

```bash
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python3 -m nzey_agent doctor

# Terminal 1
python3 -m nzey_agent serve

# Terminal 2
python3 -m nzey_agent chat
```

Docker route for the model server only:

```bash
docker run --rm \
  -p 127.0.0.1:8080:8080 \
  -v nzey-llama-cache:/root/.cache \
  ghcr.io/ggml-org/llama.cpp:server \
  -hf bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF:Q4_K_M \
  -c 16384 --jinja --host 0.0.0.0 --port 8080 --alias qwen3-4b-heretic
```

The port is published on `127.0.0.1` only. Keep it that way.

Optional systemd user service: copy
`examples/systemd/nzey-model.service` to
`~/.config/systemd/user/`, adjust the working directory if needed, then:

```bash
systemctl --user daemon-reload
systemctl --user enable --now nzey-model.service
systemctl --user status nzey-model.service
```

## Install on Android

There are two routes. Termux gives you the full agent with tools.
PocketPal gives you chat only, with no file or shell tools.

### Android route 1: Termux, full agent

1. Install Termux from F-Droid or the Termux GitHub releases page.
   The Google Play build is outdated; do not use it.
2. Open Termux and run:

```bash
pkg update && pkg upgrade -y
pkg install -y git python llama-cpp
git clone https://github.com/KiZakiXD/NZey-Local-Agent.git
cd NZey-Local-Agent
python -m nzey_agent doctor
```

Or, after cloning, run `sh scripts/install-termux.sh`.

3. Start the model in the first Termux session. Use a smaller context on
   phones:

```bash
termux-wake-lock
python -m nzey_agent serve --ctx 8192
```

4. Swipe from the left edge to open a second session, then:

```bash
cd NZey-Local-Agent
python -m nzey_agent chat
```

Phone tips:

- Keep Termux in the foreground and disable battery optimisation for it,
  or Android may kill the model server.
- Plug in power for long tasks. Expect heat and battery drain.
- If the app is killed or answers stop, lower the context to `--ctx 4096`
  and close other heavy apps.
- File tools work inside the cloned folder by default. Use
  `termux-setup-storage` only if you understand the storage permissions,
  and point `--workspace` at a folder you are willing to let tools edit.
- GPU backends on Android are experimental. Start on CPU.

### Android route 2: PocketPal, chat only

1. Install PocketPal from Google Play.
2. Open Models, tap `+`, choose Add from Hugging Face.
3. Add `bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF`.
4. Download the `Q4_K_M` file (about 2.5 GB) on Wi-Fi.
5. Load it with a 4096 or 8192 context and start chatting.

This route has no agent tools. It is the simplest way to try the model
offline on a phone.

## Using the agent

Interactive commands:

| Command | Meaning |
| --- | --- |
| `/help` | Show commands |
| `/tools` | List tools |
| `/clear` | Start a fresh session |
| `/model` | Show model and server settings |
| `/exit` | Quit |

Example tasks:

```text
List the files in this folder and explain what this project does.
Read README.md and write a short summary to summary.txt.
Search the code for "timeout" and explain where it is used.
Run the tests and fix the first failure.
Fetch https://example.com and summarise the page.
```

Useful flags:

```bash
# Safer exploration: no writes, no shell commands
python3 -m nzey_agent run --read-only "Explain this codebase"

# Approve every tool call without asking (use with care)
python3 -m nzey_agent run --yes "Create notes.txt with today's plan"

# Work in another folder
python3 -m nzey_agent chat --workspace ~/projects/my-app

# Resume the saved session
python3 -m nzey_agent chat --resume

# More tool steps for a longer task
python3 -m nzey_agent run --max-steps 40 "Refactor the parser and run tests"
```

Sessions are saved to `.nzey-agent/session.json` inside the workspace.
Delete that file to forget the session, or pass `--no-save`.

## Tools

| Tool | What it does | Asks first |
| --- | --- | --- |
| `list_files` | List workspace files | No |
| `read_file` | Read a text file with line numbers | No |
| `search_text` | Search text with a regular expression | No |
| `calculator` | Safe arithmetic | No |
| `current_time` | Local date and time | No |
| `write_file` | Create or overwrite a file | Yes |
| `edit_file` | Replace exact text in a file | Yes |
| `run_command` | Run a shell command in the workspace | Yes |
| `web_fetch` | Fetch a public web page as text | Yes |

File tools are confined to the workspace. The shell tool is not a sandbox:
once you approve a command, it runs with your user privileges. Read every
command before approving it.

## Configuration

Copy `config.example.json` to `config.json` and edit it, or use
environment variables and flags. Precedence: flags, then environment,
then `config.json`, then defaults.

| Setting | Flag | Environment variable | Default |
| --- | --- | --- | --- |
| Model profile | `--profile` | `NZEY_AGENT_PROFILE` | `qwen` |
| Server URL | `--base-url` | `NZEY_AGENT_BASE_URL` | `http://127.0.0.1:8080/v1` |
| Model name | `--model` | `NZEY_AGENT_MODEL` | `qwen3-4b-heretic` |
| Workspace | `--workspace` | `NZEY_AGENT_WORKSPACE` | `.` |
| Temperature | `--temperature` | `NZEY_AGENT_TEMPERATURE` | `0.3` |
| Max output tokens | `--max-tokens` | `NZEY_AGENT_MAX_TOKENS` | `1024` |
| Max tool steps | `--max-steps` | `NZEY_AGENT_MAX_STEPS` | `20` |
| Approval mode | `--approval` | `NZEY_AGENT_APPROVAL` | `ask` |

Custom system prompt: create `SYSTEM.md` in the workspace. Its contents
replace the default prompt.

Plugins: a plugin is a local Python file with a `register(registry)`
function. See `examples/custom_tool.py`.

```bash
python3 -m nzey_agent chat --plugin examples/custom_tool.py
```

Plugin code runs with your privileges. Only load plugins you wrote or
have read carefully.

## Model and performance tuning

Quantization choices from the same model family:

| Quant | Approx. size | Use |
| --- | --- | --- |
| `IQ4_XS` | 2.27 GB | Lowest RAM, slight quality loss |
| `Q4_K_M` | 2.50 GB | Default, best balance |
| `Q5_K_M` | 2.89 GB | Better quality, 12 GB+ RAM |
| `Q6_K` | 3.31 GB | Higher quality, 16 GB RAM |
| `Q8_0` | 4.28 GB | Near-lossless, usually unnecessary |

```bash
python3 -m nzey_agent serve --quant Q5_K_M
python3 -m nzey_agent serve --quant IQ4_XS --ctx 8192
```

Context size guide:

| Context | Use |
| --- | --- |
| 4096 | Phones with tight memory, short chat |
| 8192 | Phones and 8 GB laptops |
| 16384 | Default for laptops and desktops |
| 32768 | 16 GB+ RAM, longer files and tasks |

Other tuning:

- `--gpu-layers 99` offloads the model to a supported GPU.
- `--threads N` sets CPU threads. Start with the default; too many
  threads can make generation slower.
- `--model-file path/to/model.gguf` uses a model file you downloaded
  yourself instead of fetching from Hugging Face.
- Temperature 0.2-0.4 keeps tool calls stable. Higher values are more
  creative and less reliable for agent work.
- A 4B model is fast and light, but it will still make mistakes. Check
  important output, code, and commands yourself.

## Optional Ollama route

llama.cpp is the recommended route. If you already use Ollama on Windows,
macOS, or Linux, download the `Q4_K_M` GGUF file into this folder, then:

```bash
ollama create qwen3-4b-heretic -f Modelfile
python3 -m nzey_agent chat --base-url http://127.0.0.1:11434/v1
```

Tool-call behaviour can differ between servers. If tool calls look broken
under Ollama, switch back to llama-server.

## Security and privacy

- The model server binds to `127.0.0.1` by default. Do not port-forward
  it to the internet. For access from another device, use an SSH tunnel
  or a private network such as Tailscale, and treat the endpoint as
  sensitive.
- Approval mode `ask` is the default for writes, shell commands, and web
  fetching. `--yes` removes that protection.
- `--read-only` blocks writes and shell commands completely.
- File contents and web pages can contain prompt-injection text. The
  system prompt tells the model to treat them as data, but a small local
  model can still be fooled. Review approvals.
- The uncensored model has greatly reduced refusal behaviour. Output can be
  wrong, offensive, or unsafe to act on. You are responsible for what
  you run and publish.
- Chat history stays in the workspace session file unless you fetch web
  pages or point the agent at a remote server.

## Troubleshooting

**`llama-server was not found in PATH`**
Install llama.cpp for your platform, then open a new terminal. Run
`python3 -m nzey_agent doctor` to confirm.

**Model download is slow or stops**
The first `serve` run downloads about 2.5 GB into the llama.cpp cache.
Use a stable connection and run the same command again; completed files
are reused.

**Unknown architecture or model load error**
Update llama.cpp. Older builds may not support current Qwen templates or
the `--jinja` flag.

**Out of memory, app killed, or very slow answers**
Lower the context (`--ctx 8192` or `--ctx 4096`), try `--quant IQ4_XS`,
close heavy apps, and avoid GPU offload if it crashes.

**Port already in use**
Pick another port and point the agent at it:

```bash
python3 -m nzey_agent serve --port 8081
python3 -m nzey_agent chat --base-url http://127.0.0.1:8081/v1
```

**Tool calls appear as plain text**
Update llama.cpp, keep `--jinja` (the `serve` command adds it), and lower
the temperature. The agent also parses Qwen-style text tool calls as a
fallback.

**Windows blocks the setup script**
Review `scripts\install.ps1`, then run it with
`powershell -ExecutionPolicy Bypass -File scripts\install.ps1`.
That bypass applies to that one script run.

**Termux stops in the background**
Keep Termux in the foreground, run `termux-wake-lock`, disable battery
optimisation for Termux, and lower the context size.

**The model answers but never uses tools**
Start a fresh session with `/clear`, ask for a concrete file task, and
check `python3 -m nzey_agent tools`. Very vague prompts often get plain
chat answers from small models.

## Project structure

```text
NZey-Local-Agent/
  nzey_agent/
    agent.py     tool loop, approvals, sessions, plugins
    cli.py       chat, run, serve, doctor, tools commands
    client.py    local chat-completions client
    config.py    defaults, config file, environment, flags
    tools.py     sandboxed workspace tools
  tests/         unit tests with a fake model server
  scripts/       setup helpers for Windows, macOS/Linux, Termux
  examples/      custom tool plugin and systemd service
  Modelfile      optional Ollama route
  README.md      Chinese first, English below
  README.zh-CN.md  Chinese only
  README.en.md     English only
```

## Development

Run the tests. They use a fake local model server, so no model download
is needed:

```bash
python3 -m unittest discover -s tests -v
```

Ideas for contributors:

- More built-in tools with clear approval rules
- Better session history and search
- Optional local embeddings for workspace memory
- A small local web interface
- Voice input and output
- Vision support when a suitable small model is chosen
- Packaging for easier installation

Keep the core dependency-free if possible. New tools that change files,
run commands, or use the network must ask for approval by default.

## Credits and license

- Base model: Qwen/Qwen3-4B-Instruct-2507 by the Qwen team, Apache-2.0.
- Uncensored (heretic) build: p-e-w/Qwen3-4B-Instruct-2507-heretic, Apache-2.0.
- Default GGUF quantization:
  bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF, Apache-2.0.
- DeepSeek base model: deepseek-ai/DeepSeek-R1-0528-Qwen3-8B, MIT.
  Uncensored GGUF: richardyoung/DeepSeek-R1-0528-Qwen3-8B-heretic-GGUF, MIT.
- DeepSeek lite base: deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B, MIT.
  Uncensored GGUF: saidutta69/DeepSeek-R1-Distill-Qwen-1.5B-heretic.
- Inference engine: llama.cpp, MIT.

See `NOTICE.md` for links. The code in this repository is MIT licensed;
see `LICENSE`. Model weights keep their own license.
