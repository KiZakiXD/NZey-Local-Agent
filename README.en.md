# NZey Local Agent

## Language / 语言

**[English](README.en.md) · [简体中文（中文版）](README.zh-CN.md) · [中文 + English](README.md)**

> This page is the English version. 中文版请打开
> [README.zh-CN.md](README.zh-CN.md)，或打开 [README.md](README.md)
> 查看中文在上、英文在下的双语版。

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
