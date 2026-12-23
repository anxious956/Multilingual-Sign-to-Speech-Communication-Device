# Language model for signs without a template (Goal 2)

When no template in `src/sentence_builder.py` fits, the confirmation screen shows only the signs ("Doctor week."). This is the plan for a small offline language model that turns them into a sentence, which the user still has to confirm. **Nothing has been downloaded or measured yet.**

## What it must do

- Run offline within the proposal's budget of about 0.5 GB of memory on the Jetson.
- Keep the meaning. A fluent sentence that says something else is worse than the plain signs, because the user may confirm it at a glance.
- Answer `?` when the signs do not make a clear sentence. The screen then keeps the plain signs, as now.

It runs before the confirmation, so it does not use the 1.2 s budget, but the user waits for it. Working target: under 1 s per sentence.

## Test set

`tests/lm_cases.jsonl`: 74 test cases and 6 examples for the prompt, all from the 134-word vocabulary and none covered by a template on 23 Dec 2026. `python tools/lm_cases.py` counts them.

| Kind | Cases | Example |
|---|---|---|
| Requests | 15 | `address change want` → I want to change my address. |
| Time | 13 | `office close what time` → What time does the office close? |
| Places | 12 | `bus ticket buy where` → Where can I buy a bus ticket? |
| Negation | 11 | `appointment not tomorrow today` → My appointment is not tomorrow. It is today. |
| Unclear | 8 | `up cost mother` → `?` |
| People | 7 | `me hearing mother deaf` → I am hearing. My mother is deaf. |
| Problems | 5 | `ticket problem you help` → I have a problem with my ticket. Can you help me? |
| Two thoughts | 3 | `thirsty want water` → I am thirsty. I would like some water. |

Every case also has fluent but wrong sentences that the automatic check must refuse, for example "Water, not coffee." for `coffee not water`. The check finds lost words and a lost or invented "not". It does not notice everything a model may add, so the answers also have to be read by a person.

**Limits:** the sequences and answers were written for this test, not collected from Deaf signers, and real signing may use other orders. They need the same check by Deaf ASL users as the templates.

## Shortlist

File sizes and licences read from the Hugging Face listings on 23 Dec 2026. Memory in use will be higher than the file size and has to be measured.

| Model | Parameters | File | Size | Licence | Why |
|---|---|---|---|---|---|
| LFM2.5-350M | 354 M | `LiquidAI/LFM2.5-350M-GGUF`, Q8_0 | 379 MB | LFM 1.0: free below $10 million yearly revenue | Newest of the small ones (March 2026), fits the budget |
| Granite 4.0 350M | 352 M | `ibm-granite/granite-4.0-350m-GGUF`, Q8_0 | 378 MB | Apache 2.0 | Same size, no licence condition |
| Qwen3-0.6B | 752 M | `unsloth/Qwen3-0.6B-GGUF`, Q4_K_M | 397 MB | Apache 2.0 | Twice the parameters for the same size, stored less precisely; its "thinking" mode has to be off |
| *Qwen3.5-0.8B (comparison only)* | 873 M | `unsloth/Qwen3.5-0.8B-GGUF`, Q4_K_M | 533 MB | Apache 2.0 | Over the budget; shows what a larger model would gain |

Total: 1.15 GB for the three candidates, 1.69 GB with the comparison model. They all run in llama.cpp.

Not chosen: Gemma 3 270M (292 MB; Google's own licence and an access request for the original), SmolLM2-360M (386 MB, October 2024) and Qwen2.5-0.5B (491 MB, September 2024), both older than the models above at a similar size. FLAN-T5 base (248 M parameters) is the fallback if none is good enough: it would need training on our own examples.

## How it will be decided

1. Same prompt with the 6 examples for every model, no randomness, the 74 test cases once each. The prompt is written on the examples only.
2. Report per kind: passed the check, lost or invented "not", answered `?` correctly, time per sentence, memory in use.
3. Read every answer that passed. A sentence that adds or changes meaning counts as wrong.
4. A model is used only if it never turns a negation around on this set, and is wrong clearly less often than it helps. Otherwise the plain signs stay.
5. In the device, the general part of the check (every sign is represented, "not" neither lost nor added) runs on every answer; when it fails, the plain signs are shown.
