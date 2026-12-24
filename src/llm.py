"""Local LLM helper (vLLM, Qwen2.5-7B-Instruct-AWQ), deterministic greedy decoding."""
MODEL = "Qwen/Qwen2.5-7B-Instruct-AWQ"
SYSTEM = "Answer using only the conversation. Reply with the requested facts only, no explanation."


def load(max_len=8192, prefix_caching=True):
    from vllm import LLM
    return LLM(model=MODEL, dtype="half", max_model_len=max_len, gpu_memory_utilization=0.80,
               enable_prefix_caching=prefix_caching, seed=0)


def chat(llm, prompts, max_tokens=64, system=SYSTEM):
    from vllm import SamplingParams
    sp = SamplingParams(temperature=0.0, max_tokens=max_tokens)
    msgs = [[{"role": "system", "content": system}, {"role": "user", "content": p}] for p in prompts]
    return [o.outputs[0].text for o in llm.chat(msgs, sp)]
