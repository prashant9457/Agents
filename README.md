# Let's build agents

## What this project does

This is a small Python command-line AI agent. You type a question in the terminal, and the agent asks the `qwen3:4b` model to answer it. The model runs through Ollama. The project uses the OpenAI Python package as its client to send chat-completion requests to Ollama's OpenAI-compatible API; it does not need to send those requests to OpenAI's hosted service.

The agent can also use Python tools defined in `tools.py`:

- get the current date and time
- look up weather for a city
- return the configured user city (`Agra`)

When Qwen decides a tool is needed, it asks for that tool by name and supplies its arguments. `main.py` runs the matching Python function, sends the result back to the model, and lets the model produce a final reply. `MAX_STEPS` limits how many model rounds this process can use for one question.

## `MAX_STEPS`

`MAX_STEPS` is the per-question limit on how many times the program asks the model for a response. Each iteration of the tool-calling loop is one model round. The model may need one round to request a tool and another to read its result and write an answer. Multiple tool calls can happen in the same round.

The current setting is in `main.py`:

```python
MAX_STEPS = 5
```

Change the number there to adjust the limit. It is currently a Python constant, so setting a `MAX_STEPS` environment variable will not change it.

### Examples

- **Simple question:** "Explain what a Python list is." The model can answer directly, using 1 step.
- **One tool call:** "What time is it?" The model requests the time tool, then usually needs another step to turn the tool result into a reply. A limit of 2 is enough for this typical flow.
- **More involved request:** "Check the weather in Agra and summarize it." The model may need tool-call and follow-up rounds. A limit of 5 gives it more room.

For example, to keep each question to at most 3 model requests, set:

```python
MAX_STEPS = 3
```

A larger value allows more tool-calling rounds, but can use more API requests. A smaller value stops sooner. If the model requests a tool on the final allowed round, the program runs the tool but does not get another model round to use its result; it prints `Sorry, I could not finish this within the step limit`.

## Current limitations

- Each model round in a tool-calling loop adds response time and uses tokens.
- Chained tool calls can continue indefinitely if there is no step limit. This project currently caps the loop with `MAX_STEPS`.
- Smaller models may struggle with multi-step planning and can call tools in the wrong order.
- LLM responses are non-deterministic, so the same request may behave differently between runs, which makes bugs harder to reproduce and debug.
- Prompt injection in user input or tool results may influence the model to make unintended tool calls or produce unsafe responses.
