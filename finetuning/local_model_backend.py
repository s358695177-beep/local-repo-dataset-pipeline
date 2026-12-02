"""Serve offline generation with optional Astra weights over JSON lines."""

import json
import sys
from pathlib import Path

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer


def reply(value):
    print(json.dumps(value, ensure_ascii=True), flush=True)


def main():
    path = Path(sys.argv[1])
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    tokenizer.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        path, local_files_only=True, trust_remote_code=False,
        dtype=torch.bfloat16 if device == "cuda" and torch.cuda.is_bf16_supported() else torch.float32,
        device_map={"": device},
    ).eval()
    backend = {"device": device, "torch": torch.__version__, "transformers": transformers.__version__}
    if len(sys.argv) > 2:
        from smoke_test import attach_saved_adapter, check_reloaded_weights

        adapter = Path(sys.argv[2]).resolve(strict=True)
        model = attach_saved_adapter(model, adapter)
        backend.update(adapter_path=str(adapter), adapter_reload=check_reloaded_weights(model, adapter))
    reply(backend)
    for line in sys.stdin:
        request = json.loads(line)
        messages = request.get("messages_batch") or [request["messages"]]
        prefix = request.get("assistant_prefix")
        if prefix:
            prompts = [tokenizer.apply_chat_template(item + [{"role": "assistant", "content": prefix}],
                                                     tokenize=False, continue_final_message=True)
                       for item in messages]
        else:
            prompts = [tokenizer.apply_chat_template(item, tokenize=False, add_generation_prompt=True)
                       for item in messages]
        batch = tokenizer(prompts, padding=True, return_tensors="pt", add_special_tokens=False).to(device)
        length = batch.input_ids.shape[1]
        with torch.inference_mode():
            generated = model.generate(**batch, max_new_tokens=request["max_new_tokens"], do_sample=False,
                                       temperature=None, top_p=None, top_k=None)
        results = []
        for row, mask in zip(generated[:, length:], batch.attention_mask):
            token_ids = row.tolist()
            eos = tokenizer.eos_token_id
            count = token_ids.index(eos) + 1 if eos in token_ids else len(token_ids)
            results.append({"text": tokenizer.decode(token_ids[:count], skip_special_tokens=True).strip(),
                            "prompt_tokens": int(mask.sum().item()), "generated_tokens": count,
                            "hit_limit": count >= request["max_new_tokens"] and eos not in token_ids})
        reply(results if "messages_batch" in request else results[0])


if __name__ == "__main__":
    main()
