_From host terminal_
```bash
curl http://localhost:12434/engines/v1/chat/completions \
  -Headers @{ "Content-Type" = "application/json" } \
  -d '{
    "model": "ai/llama3.2:1B-Q8_0",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Write 500 words about the fall of Rome."
      }
    ]
  }'
```
<!-- Invoke-WebRequest -Uri "http://localhost:12434/engines/v1/chat/completions" -Method POST -Headers @{ "Content-Type" = "application/json" } -Body '{"model":"ai/smollm2:135M-Q2_K","messages":[{"role":"system","content":"You are a helpful assistant."},{"role":"user","content":"Write 500 words about the fall of Rome."}]}' -->

<!-- $r = Invoke-WebRequest `
  -Uri "http://localhost:12434/engines/v1/chat/completions" `
  -Method POST `
  -UseBasicParsing `
  -Headers @{ "Content-Type" = "application/json" } `
  -Body '{"model":"ai/smollm2:135M-Q2_K","messages":[{"role":"system","content":"You are a helpful assistant."},{"role":"user","content":"Write 500 words about the fall of Rome."}]}'
($r.Content | ConvertFrom-Json).choices[0].message.content -->

_From within a container_
```bash
curl http://model-runner.docker.internal/engines/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "ai/llama3.2:1B-Q8_0",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Write 500 words about the fall of Rome."
      }
    ]
  }'
```