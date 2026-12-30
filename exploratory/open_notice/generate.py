"""CPU generation. Only public synthetic prompts enter inference."""

import argparse
import hashlib
import json
from pathlib import Path

from exploratory.open_notice.design import MODELS, cases


def render(prompt):
    return (
        "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n"
        f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    )


def run(model, path, output):
    from llama_cpp import Llama

    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != MODELS[model]:
            raise ValueError("Unrecognized model")
    llm = Llama(
        model_path=path,
        n_ctx=256,
        n_threads=1,
        n_threads_batch=1,
        n_gpu_layers=0,
        seed=42,
        verbose=False,
    )
    prior = output.read_text().splitlines() if output.exists() else []
    with output.open("a", encoding="utf8") as f:
        for k, (key, question) in enumerate(cases()):
            message = render(question).encode()
            ids = llm.tokenize(message, add_bos=False, special=True)
            meta = [model, key, hashlib.sha256(message).hexdigest(), len(ids)]
            if k < len(prior):
                if json.loads(prior[k])[:4] != meta:
                    raise ValueError("Resume mismatch")
                continue
            llm.reset()
            result = llm.create_completion(
                ids, temperature=0, max_tokens=8, stop=["\n", "<|im_end|>"]
            )["choices"][0]
            print(json.dumps([*meta, result["text"], result["finish_reason"]]), file=f, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("path")
    parser.add_argument("output", type=Path)
    run(**vars(parser.parse_args()))
