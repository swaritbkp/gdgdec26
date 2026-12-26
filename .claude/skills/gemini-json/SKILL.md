---
name: gemini-json
description: How to call Gemini for schema-valid JSON in this project, with mock and fallback. Use before writing app/gemini.py.
---
1. Check the installed google-genai: `from google.genai import types`; GenerateContentConfig has system_instruction, response_mime_type, response_schema.
2. Call in a thread: `await asyncio.wait_for(asyncio.to_thread(client.models.generate_content, ...), 20)`.
3. Parse `Schema.model_validate_json(resp.text)`; on ValidationError/timeout retry once, then raise ModelError.
4. Callers handle ModelError: tagger leaves entries untagged and retries next cycle; pact uses matching.fallback_pairs.
5. Mock (GEMINI_MOCK=1): tag via fixtures/mock_tags.json regex rules (first match, else default, ok=true);
   pact = fallback_pairs + fixtures/mock_pact.json text for every group.
6. Log model, batch size, latency ms, ok/fail. Never log names or kasams at INFO level.
