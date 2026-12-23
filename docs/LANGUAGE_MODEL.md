# Language model for signs without a template (Goal 2)

When no template in `src/sentence_builder.py` fits, the confirmation screen shows only the signs ("Doctor week."). This is the plan for a small offline language model that turns them into a sentence, which the user still has to confirm. **First result (23 Dec 2026): none of the three candidates is good enough with a prompt alone, so the plain signs stay.** Templates for the regular patterns were added instead. They cover the phrases they were written for, but only half of the new sequences in the newest blind set (25 of 50). See Results and After more templates.

## What it must do

- Run offline within the proposal's budget of about 0.5 GB of memory on the Jetson.
- Keep the meaning. A fluent sentence that says something else is worse than the plain signs, because the user may confirm it at a glance.
- Answer `?` when the signs do not make a clear sentence. The screen then keeps the plain signs, as now.

It runs before the confirmation, so it does not use the 1.2 s budget, but the user waits for it. Working target: under 1 s per sentence.

## Test set

`tests/lm_cases.jsonl`: 74 test cases and 6 examples for the prompt, all from the 134-word vocabulary and none covered by a template when the set was written (23 Dec 2026). `python tools/lm_cases.py` counts them.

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
| Qwen3-0.6B | 596 M | `unsloth/Qwen3-0.6B-GGUF`, Q4_K_M | 397 MB | Apache 2.0 | About 1.7 times the parameters for the same size, stored less precisely; its "thinking" mode has to be off |
| *Qwen3.5-0.8B (comparison only)* | 873 M | `unsloth/Qwen3.5-0.8B-GGUF`, Q4_K_M | 533 MB | Apache 2.0 | Over the budget; shows what a larger model would gain |

Total: 1.15 GB for the three candidates, 1.69 GB with the comparison model. They run in Ollama or llama.cpp. The comparison model was not downloaded.

Not chosen: Gemma 3 270M (292 MB; Google's own licence and an access request for the original), SmolLM2-360M (386 MB, October 2024) and Qwen2.5-0.5B (491 MB, September 2024), both older than the models above at a similar size. FLAN-T5 base (248 M parameters) is the fallback if none is good enough: it would need training on our own examples.

## How it will be decided

1. Same prompt with the 6 examples for every model, no randomness, the 74 test cases once each. The prompt is written on the examples only.
2. Report per kind: passed the check, lost or invented "not", answered `?` correctly, time per sentence, memory in use.
3. Read every answer that passed. A sentence that adds or changes meaning counts as wrong.
4. A model is used only if it never turns a negation around on this set, and is wrong clearly less often than it helps. Otherwise the plain signs stay.
5. In the device, the general part of the check (every sign is represented, "not" neither lost nor added) runs on every answer; when it fails, the plain signs are shown.

## Results, 23 Dec 2026

`tools/compare_lms.py` with Ollama 0.40.3 on a laptop processor (4 threads, no graphics card), one prompt with the 6 examples, temperature 0, one run.

| | LFM2.5-350M | Granite 4.0 350M | Qwen3-0.6B |
|---|---|---|---|
| Passed the automatic check | 28 / 74 | 31 / 74 | **48 / 74** |
| Negation (11 cases) | 4 | 4 | 7 |
| Unclear signs answered `?` (8 cases) | 3 | 0 | 0 |
| Lost a "not" | 2 | 5 | 0 |
| Time per sentence, median / slowest | 1.85 / 2.36 s | 0.57 / 0.93 s | 0.51 / 0.85 s |
| Memory in use | 425 MB | 424 MB | 537 MB |

**The check is generous.** Reading Qwen's 48 passes, only about 18 are clear sentences with the right meaning, such as "My father is sick and needs a doctor now." (one reader, not a formal rating). Most others repeat the signs ("Doctor ready when?"), and some change the meaning:

| Signs | Answer | Model | Refused by the check |
|---|---|---|---|
| `he deaf me hearing` | I am deaf, he is hearing. | Qwen | yes |
| `appointment not tomorrow today` | Appointment not today. | Qwen | yes |
| `not coffee want water` | I want water, not coffee. (correct) | Qwen | passed |
| `ticket problem you help` | I would like to help with the ticket problem. | Qwen | **no** |
| `not my bag` | I am not my bag. | Qwen | **no** |
| `you sell ticket` | I am a ticket. Can you sell it, please? | Granite | **no** |
| `me not have appointment want doctor` | I would like to change my appointment to tomorrow. | Granite | yes |

**Decision by the rules above:** no model is used. All three reversed or dropped meaning in a negation case, none reliably says `?`, and Qwen, the best one, also needs slightly more than the 0.5 GB budget.

**Limits:** one prompt, in capitals, was tried; another prompt may do somewhat better. It was not tuned further because the test answers have now been seen. Laptop times are not Jetson times.

## After more templates, 23 Dec 2026

Templates for the regular patterns (when / where / how long, "is it OK if I ...", problems, negation, two short statements) were added to `src/sentence_builder.py`.

| | Before | After |
|---|---|---|
| Test cases with a meaning (66): right sentence | 0 | **65** |
| Unclear test cases (8): left as plain signs | 8 | 8 |
| New sequences (40), written before the templates | 3 | **39** |

- The templates were written with the 74 cases in view, so 65 is not a fair score. The 40 new sequences are fairer, but the same author wrote them, right after the 74 cases, so they follow similar patterns. Coverage in real use will be lower.
- In 160,000 random sequences of 3 or 4 signs no "not" was lost or invented. 5.4% (3 signs) and 0.9% (4 signs) got a sentence, often a silly one ("Where can I buy a good hospital?"), but one that says what was signed.
- Not covered: `my mother hospital where` and `me not have ticket want buy`.
- Some templates choose between a question and a statement, because facial expression is not recognised (`bus leave now` → "Is the bus leaving now?"). Deaf ASL users should check these first.

## More cases, 23 Dec 2026

84 "counter" cases were written by situation (desk, health, shop, travel, talk), scored first and only then used to improve the templates. After that, 44 blind sequences were written and only scored.

| Set | Before any fix | After fixing |
|---|---|---|
| Counter cases (84; first scored as 85) | about 39 right, 5 wrong, 41 without a sentence | 83 right, 1 without a sentence |
| **Blind sequences (44)** | **14 with a sentence, 30 without** | not used for fixing |

- **At this point the blind set was the number to quote: about a third** (replaced by the second blind set below). The other sets were used to write templates, so their final scores say little about new phrases.
- All 14 blind sentences keep the meaning in one reader's judgement. When templates fail, they mostly fail safely: the user sees the plain signs.
- The five wrong sentences and one found later were real errors, such as `pain finish` → "I am in pain. I am finished." and `mother sick yesterday now fine` → "... I am fine now." The second part of a sentence is now never about the signer by default when the first part is about someone else.
- One ambiguous case was removed (`me drink coffee not want water`: the "not" can belong to the coffee or to the water).
- Many blind sequences without a sentence are longer or join two thoughts. This is where a trained model could help.

## Short gaps and a second blind set, 23 Dec 2026

Templates were added for the short gaps the first blind set showed (`bus not come`, `door close`) and for the patterns behind them: not coming, why, when can I, meeting, paying, directions, "your mother". The first blind set now has 39 of 44 with a sentence, but it was used for fixing, so that is no longer a fair score.

The second set, `tests/blind_sequences_2.txt`, has 60 sequences with their intended meaning. A separate AI agent wrote it from the 134-word list only, without seeing the templates or the older tests. The templates were committed before the set was opened (38bf8d0).

| Second blind set | With a sentence |
|---|---|
| Before the short-gap templates | 20 of 60 |
| **After** | **27 of 60 (45%)** |
| 2 signs | 14 of 15 |
| 3 signs | 6 of 20 |
| 4 signs | 5 of 15 |
| 5 or 6 signs | 2 of 10 |

- Of the 27 sentences, one reader judged 25 right, 1 wrong (`you deaf same`, "are you deaf too", → "Are you deaf? The same, please.") and 1 doubtful (`bag big different have`).
- **Word order is a main cause of the misses:** `friend my deaf`, `appointment my when`, `ticket me buy yesterday`, `phone sell you`. The same signs in another order often have a template.
- **MY and YOUR after the noun are now accepted** (`friend my deaf` → "My friend is deaf."), unless another noun follows (`doctor my mother sick` stays as signs). The set now gives 29 of 60, but the two new ones prompted the rule. Without those two it is still 27 of 58 (47%), so the rule gained nothing on the lines it was not written for.
- **The action may now follow its object or place, and the person may come between or after them** (`ticket me buy yesterday` → "I bought a ticket yesterday.", `phone sell you` → "Do you sell phones?"). This reordering is tried only when no template fits, so sentences that already worked do not change. `mother call` stays as signs, because it is not clear who calls whom. The set now gives 33 of 60, but the four new ones prompted the rule. Without all six lines used so far it is 27 of 54, the same 27 as before.
- No fluent signer has checked these sequences, so real signing may score differently.
- Two of the 60 lines were already in older tests. Without them the first score is 25 of 58 (43%).

## Third blind set, 23 Dec 2026

`tests/blind_sequences_3.txt`: 60 sequences by a separate AI agent with the same brief. It opened only the word list, but its start-up context showed it three examples of earlier fixes (`bus not come`, `friend my deaf`, `appointment my when`). Scored once with the templates frozen at 957099e; nothing was changed afterwards.

By chance 10 of the 60 were already in older tests, so **the number to quote is 25 of the 50 new ones (50%)**. All 60 give 34.

| Templates | 50 new sequences with a sentence |
|---|---|
| Before the short gaps | 20 |
| With the short gaps | 21 |
| With MY / YOUR after the noun | 24 |
| With the action after its object | 25 |

| Length (all 60) | With a sentence |
|---|---|
| 2 signs | 14 of 15 |
| 3 signs | 11 of 20 |
| 4 signs | 6 of 15 |
| 5 or 6 signs | 3 of 10 |

- One reader judged the 34 sentences: 31 right, 1 doubtful, 2 wrong. Of the 25 new ones: 22 right, 1 doubtful, 2 wrong.
- Wrong: `coffee small` ("a small coffee, please") → "The coffee is small." and `name my write` ("should I write my name?") → "Can you write down my name?" The second one had no sentence before the MY / YOUR rule. Doubtful: `medicine me take when` → "When can I take some medicine?"
- The misses are mostly longer messages with two thoughts, `more` as a comparison (`water cost more why`) and uncommon combinations (`nice day`, `mother hospital stay`).
- 50 sequences is a small sample, and no fluent signer has checked them.
- This set stays unfixed as the yardstick.

## Next

1. Collect sign sequences from Deaf ASL users at a service counter and count how many have a template. That number decides whether a language model is needed at all.
2. If it is, train a small one on our own sign and sentence pairs instead of relying on a prompt, and test it on those collected sequences.
