# Notices

This repository contains agent code only. Model weights are not included and
are downloaded separately on first run.

- Base model: Qwen/Qwen3-4B-Instruct-2507, by the Qwen team, Apache-2.0.
  https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507
- Decensored build: p-e-w/Qwen3-4B-Instruct-2507-heretic, Apache-2.0.
  https://huggingface.co/p-e-w/Qwen3-4B-Instruct-2507-heretic
- Default GGUF quantization:
  bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF, Apache-2.0.
  https://huggingface.co/bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF
- Inference engine: llama.cpp, MIT.
  https://github.com/ggml-org/llama.cpp

The decensored build has reduced refusal behaviour. Output can be wrong,
offensive, or unsafe to act on. Review tool calls before approving them and
follow the laws that apply where you live.
