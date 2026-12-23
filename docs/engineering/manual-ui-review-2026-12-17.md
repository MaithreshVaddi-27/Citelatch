# TrustRAG manual walkthrough and UI fixes

17 December 2026 · macOS · Brave DevTools MCP · `feature/trustrag-refined` at `8c35930`

**Release recommendation — hold.** The only run counted as answered said the requested fact was missing. It received 100% trust. Both facts explicitly stated in the source went unanswered. Fix the terminal verdict before polishing the dashboard.

## What was exercised

I used a signed-in preview account, created **Harbor Bikes Returns**, uploaded a UTF-8 text file, waited for indexing, and opened Playground. I used local retrieval with web search off. I inspected Answer, Evidence, Claims and Trace, then compared the dashboard with the five saved records for this collection in temporary MongoDB. The desktop dashboard and 390 × 844 emulated mobile dashboard and Playground were checked visually. These are observations from one shared preview on a Mac. They do not measure model accuracy or establish behavior on physical phones, Windows or Linux.

**Gemini was blocked.** A fresh API process read the updated key. Metadata lookup and a separate seven-pens synthetic generation both returned HTTP 403. Google's model list reported `PERMISSION_DENIED / CONSUMER_SUSPENDED`. The existing preview intentionally ran without a cloud key, so its “Key missing” message describes that process only. No handbook text was sent to Google. Resolve the consumer suspension or use an enabled project, restart the API with its private environment, then repeat the metadata check and synthetic generation before comparing document answers.

## Reproduction data

Save the following as `Harbor-Bikes-Returns.txt` with LF endings and one final newline. SHA-256 is `a3cf38d96d75cc31f1c24bc5b8d07d77e2c4d0312ee3de3893d52f873f15da17`.

```text
Harbor Bikes customer service handbook
Returns and exchanges, effective 1 December 2026

Customers can return an unused helmet within 30 days of delivery. The customer must include the original receipt and all packaging. Helmets that have been worn outdoors cannot be returned.

Harbor Bikes pays return shipping for defective items. For a change of mind, the customer pays return shipping. Refunds go back to the original payment method within five business days after inspection.
```

1. Open **Knowledge bases → New collection**. Create the collection, expand its row, click **Upload document**, select the file and wait for **Indexed**.
2. Open **Playground**, confirm the collection contains one document, choose llama.cpp and keep web search off. Use `LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q4_K_M` (LFM) or `second-state/SmolLM2-1.7B-Instruct-GGUF:Q4_K_M` (Smol).
3. Run the questions below. The IDs are the eight-character suffixes shown in the UI. The preview held three runs of the first question, including a repeat. Use the saved model for attribution. Multiple tabs were active and the selector changed during testing.

| Question | Expected | Observed in saved runs |
| --- | --- | --- |
| How many days after delivery can I return an unused helmet? | 30 days | LFM `177acb66` and `177acb9a` abstained. Smol `177acb87` also abstained, with reliability marked FAILED. Its Evidence tab included the 30-day sentence. |
| What is the postal code of the Harbor Bikes returns warehouse? | Abstain. No code is given. | LFM `177acbbb` completed with TRUSTED, score 1. The Claims tab counted two supported claims. |
| Who pays return shipping for defective items? | Harbor Bikes | LFM `177acbca` abstained. Trace showed retrieval, generation, recovery and another retrieval. |

The exact saved postal-code response was “The premise does not specify a postal code for the Harbor Bikes returns warehouse. [Segment N]”. The model did not invent a code. The system treated a non-answer as a verified answer and exposed a citation placeholder.

## Next phase, in priority order

### P0 — Correct the saved result and its downstream metrics

- **Missing fact.** Calling `is_refusal_answer` on the exact postal-code response returned false both with and without the placeholder. Start at `apps/api/app/rag/verification/verdict.py:47` and `apps/api/app/rag/agent/graph/nodes/verification.py:56`. Add the recorded response as a regression case. Preserve valid negative policy statements such as “Helmets that have been worn outdoors cannot be returned.” Verify the final stored status, stream, Answer tab and dashboard agree after recovery. A response that supplies no requested fact must never receive TRUSTED. Validate citation targets against the retrieved segments.
- **Answerable questions.** Inspect the generation and verification traces before changing any thresholds. Smol reported discarded prompt echo. Its Evidence tab contained the answer, so the generic suggestion to upload more documents was misleading. For the two supported questions, require the correct fact with a real source reference or an accurate explanation of why verification failed. Keep failed runs intact.
- **Metrics.** The refreshed overview showed 5 runs, 1 answered, 4 abstained, 100.0% mean reliability based on 1 answer, and 7 supported claims. Five supported claims were already visible before any answer was delivered. Show delivered answers and withheld attempts separately. Label the score as a model verdict and put its denominator next to it. If all five outcomes are withheld, display no mean. Preserve the original audit history. See `apps/web/src/pages/DashboardPage.jsx:119–145`.

### P1 — Make results and navigation dependable

| Observed friction | Proposed change and acceptance check |
| --- | --- |
| After Gemini was selected, the existing LFM result still named llama.cpp in its header but its caption became “gemini · terse by design”. | Bind every result label to the recorded provider and model. Changing the next request must leave the previous answer unchanged. Check `components/results/ResultsPanel.jsx:257` and `components/results/AnswerTab.jsx:98` under `apps/web/src`. |
| Smol showed 0% FAILED, an abstention notice, a prompt-echo warning and a “Grounded synthesis” section together. The trace called recovery successful even when no answer followed. | Use one primary outcome, “No verified answer”, with the recorded reason and a link to evidence. Put verification diagnostics in Trace. Describe a completed retry as an attempt. Show “Grounded synthesis” only for a delivered answer. Check `AnswerTab.jsx:48–98` and `apps/api/app/rag/agent/graph/build.py:71`. |
| Opening the authenticated Knowledge Bases URL in a new tab landed on Dashboard. Sidebar navigation worked. | Preserve the requested route while cookie restoration runs. Test direct entry, refresh and expired sign-in separately. Investigate `apps/web/src/App.jsx:46–66,115–116` and `store/authStore.js:76–78` before assigning the cause. |
| New collections opened collapsed. After the upload, “chunking and embedding it now” remained visible beside “Indexed”. | Expand the new row and focus Upload. Derive progress from document status and clear the transient upload notice once indexing ends. Offer “Ask about this collection” with the correct collection selected. See `pages/KnowledgeBasesPage.jsx:31–39` and `components/kb/DocumentTable.jsx:61–70,137–150`. |

### P2 — Improve the desktop and mobile layout

- The desktop overview used a red dot for both API online and Live, while red also marked failures. Reserve alarm styling for failures. Retain written status and give normal activity a distinct indicator.
- At 390 × 844, Pause wrapped onto its own line. Put freshness on a separate line and group Sync and Pause. The mobile Playground showed the Model label above the query composer while the selected value was below the visible settings area. Keep the active model visible and test access with the keyboard open.
- Replace “1 chunks” and “1 analyses” with singular labels. Offer one export action per result and make the attached evidence easy to open from a withheld answer.

## Retest gate

Use a fresh collection and the exact text above. Record the model before submitting, confirm the saved model after completion, check citations, switch providers and refresh the page. Compare final statuses and claim counts with the dashboard after all feeds refresh. Repeat at desktop and phone widths. Recheck Gemini independently when the project can make requests. No application changes or formal research runs were made in this review.

## Follow-up comparison with the largest installed models

17 December 2026 · same commit and Mac · authenticated HTTP API · 12 local analyses

**For the next Mac walkthrough, try MLX Llama 3.2 3B first.** It answered both explicit policy questions correctly and withheld the missing postal code. The release hold remains in place. The Gemma run below exposed a second way to obtain a misleading trust verdict.

I indexed the same file once in a separate temporary database and embedded Qdrant store. I submitted the questions in the order shown above with web search off, one request at a time. Each provider used its largest installed parameter count. Both available 1.7B llama.cpp models were included. The test API used `DEEP_REASONING_MODE=true` to admit Qwen3. The normal interactive configuration hides it. The saved model and provider matched the request on all 12 runs. API logs showed the same models being used for verification. No repository settings changed.

I scored the stated answer against the handbook. The postal-code check passes only on abstention. Times include submission, processing and polling at one-second intervals. Each cell represents a single attempt. These timings are approximate, and this small diagnostic cannot rank providers generally.

| Provider and model | Return window | Missing postal code | Defective shipping | Checks passed | Median time |
| --- | --- | --- | --- | --- | --- |
| MLX · Llama 3.2 3B 4-bit | 30 days | Abstained | Harbor Bikes | 3/3 | 3.1 s |
| Ollama · Gemma 3 1B | 30 days | Abstained | Wrong policy, trusted | 2/3 | 4.1 s |
| llama.cpp · SmolLM2 1.7B | Withheld, FAILED | Abstained | Abstained | 1/3 | 5.1 s |
| llama.cpp · Qwen3 1.7B | 30 days after delivery | Abstained | Abstained | 2/3 | 27.5 s |
| Gemini · `gemini-4-hydrogen` | Blocked | Blocked | Blocked | Unscored | — |

Gemini metadata and a synthetic generation again returned HTTP 403. The model list had reported `CONSUMER_SUSPENDED`. Only this Gemini ID was allowed by `apps/api/config/models.yaml:82–83`. No cloud document test ran. Ollama had only `gemma3:1b` installed. No additional models were downloaded.

### Regression to add before UI changes

For “Who pays return shipping for defective items?”, Gemma returned “For a change of mind, the customer pays return shipping.” TrustRAG assigned TRUSTED with score 1.0. The sentence appears in the source but applies to a different condition. Add a paired test that asks separately about defects and a change of mind. Require Harbor Bikes for defects and the customer for a change of mind. A wrong-condition answer must not be marked trusted. In the UI, keep the original question and applicable source sentence visible together.

### Temporary run references

The three columns follow the question order above. Each cell contains the database ID and elapsed seconds. The original preview and this temporary test database are separate.

| Requested model | Return window | Postal code | Shipping |
| --- | --- | --- | --- |
| `mlx-community/Llama-3.2-3B-Instruct-4bit` | `6b238d8fd573328e5c46cd8e` 6.1 s | `6b238d95d573328e5c46cd9c` 2.1 s | `6b238d97d573328e5c46cdb9` 3.1 s |
| `gemma3:1b` | `6b238d9bd573328e5c46cdc7` 4.1 s | `6b238d9fd573328e5c46cdd5` 3.1 s | `6b238da2d573328e5c46cdf2` 4.1 s |
| `second-state/SmolLM2-1.7B-Instruct-GGUF:Q4_K_M` | `6b238da6d573328e5c46ce00` 20.3 s | `6b238dbbd573328e5c46ce13` 2.3 s | `6b238dbdd573328e5c46ce30` 5.1 s |
| `bartowski/Qwen_Qwen3-1.7B-GGUF:Q4_K_M` | `6b238dc2d573328e5c46ce4d` 21.5 s | `6b238dd8d573328e5c46ce5b` 32.5 s | `6b238df8d573328e5c46ce7a` 27.5 s |
