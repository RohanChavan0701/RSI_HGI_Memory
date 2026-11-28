"""gpt-oss-120b and gpt-oss-20b behind vLLM's OpenAI-compatible server on Modal, for the memory-record study.

The study's models (``experiments/memory-records.toml``) point here instead of W&B Inference: see the analysis plan's
Deviations. One H100 per model, one container at most, scaled to zero after ``SCALEDOWN_S`` idle seconds, so the GPU
is billed only while the study sends requests.

::

    uvx modal secret create hgi-vllm VLLM_API_KEY=<a long random string>   # once; the same string goes in .env.modal
    uvx modal deploy cloud/modal_vllm.py                                  # prints the two URLs
    uvx modal app stop hgi-vllm                                           # when the study is done

The server refuses a request without the key (vLLM ``--api-key``). Weights are cached in the ``chiron-hf-cache``
volume the QualityBench sweep already filled for other models; gpt-oss is not gated, so no Hugging Face token is
needed. Pinned to the vLLM release the QualityBench sweep ran on Modal (``Chiron/rsi_pilot/cloud/modal_qb_sweep.py``).

Prices (https://modal.com/pricing, read 2026-11-28): H100 0.001097 USD/s, CPU 0.0000131 USD/core/s,
memory 0.00000222 USD/GiB/s, so about 4.1 USD per container-hour with the CPU and memory below.
"""

from __future__ import annotations

import os
import subprocess

import modal

APP_NAME = "hgi-vllm"
VLLM_VERSION = "0.34.0"
GPU = "H100"
CPU = 4.0
MEM_MIB = 32768
SCALEDOWN_S = 300
STARTUP_S = 30 * 60
"""First start downloads the weights (about 65 GB for 120b) into the cache volume; later starts read them back."""
MAX_INPUTS = 64
"""Concurrent requests one container takes; the study sends at most an arm's ``concurrency``."""
MAX_MODEL_LEN = 65536
"""A task's conversation stays well under this (about 35k tokens at the 8-turn limit)."""
HF_MOUNT = "/vol/hf"

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(f"vllm=={VLLM_VERSION}")
    .env({"PYTHONUNBUFFERED": "1", "HF_HOME": f"{HF_MOUNT}/hf_home", "VLLM_DO_NOT_TRACK": "1"})
)
hf_vol = modal.Volume.from_name("chiron-hf-cache", create_if_missing=True, version=2)
app = modal.App(APP_NAME, image=image)


def _serve(model: str) -> None:
    subprocess.Popen(["vllm", "serve", model, "--served-model-name", model, "--host", "0.0.0.0", "--port", "8000",
                      "--api-key", os.environ["VLLM_API_KEY"],
                      "--tool-call-parser", "openai", "--enable-auto-tool-choice",
                      "--max-model-len", str(MAX_MODEL_LEN)])


_common = dict(gpu=GPU, cpu=CPU, memory=MEM_MIB, volumes={HF_MOUNT: hf_vol}, secrets=[modal.Secret.from_name("hgi-vllm")],
               scaledown_window=SCALEDOWN_S, max_containers=1, timeout=24 * 3600)


@app.function(**_common)
@modal.concurrent(max_inputs=MAX_INPUTS)
@modal.web_server(port=8000, startup_timeout=STARTUP_S)
def gpt_oss_120b() -> None:
    _serve("openai/gpt-oss-120b")


@app.function(**_common)
@modal.concurrent(max_inputs=MAX_INPUTS)
@modal.web_server(port=8000, startup_timeout=STARTUP_S)
def gpt_oss_20b() -> None:
    _serve("openai/gpt-oss-20b")
