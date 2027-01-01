# Notices

This repository contains agent code only. Model weights are not included and
are downloaded separately on first run.

- Base model: Qwen/Qwen3-4B-Instruct-2507, by the Qwen team, Apache-2.0.
  https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507
- Uncensored build: p-e-w/Qwen3-4B-Instruct-2507-heretic, Apache-2.0.
  https://huggingface.co/p-e-w/Qwen3-4B-Instruct-2507-heretic
- Default GGUF quantization:
  bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF, Apache-2.0.
  https://huggingface.co/bartowski/p-e-w_Qwen3-4B-Instruct-2507-heretic-GGUF
- DeepSeek base model: deepseek-ai/DeepSeek-R1-0528-Qwen3-8B, MIT.
  https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B
- DeepSeek uncensored GGUF:
  richardyoung/DeepSeek-R1-0528-Qwen3-8B-heretic-GGUF, MIT.
  https://huggingface.co/richardyoung/DeepSeek-R1-0528-Qwen3-8B-heretic-GGUF
- DeepSeek lite base: deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B, MIT.
  Uncensored GGUF: saidutta69/DeepSeek-R1-Distill-Qwen-1.5B-heretic.
  https://huggingface.co/saidutta69/DeepSeek-R1-Distill-Qwen-1.5B-heretic
- Inference engine: llama.cpp, MIT.
  https://github.com/ggml-org/llama.cpp

The uncensored builds have greatly reduced refusal behaviour. Output can be wrong,
offensive, or unsafe to act on. Review tool calls before approving them and
follow the laws that apply where you live.
