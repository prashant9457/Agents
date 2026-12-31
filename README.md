# Let's Build Agents

This project contains a streaming command-line AI assistant with tool calling, along with separate experiments for semantic search over a small document collection.

## How the assistant works

- The chat model is `qwen3:4b`, served by Ollama.
- `ai_assistant.py` uses the OpenAI Python package to call Ollama through its OpenAI-compatible API. The `BASE_URL` setting points the client at the model server; the package name does not mean chat requests have to go to OpenAI's hosted service.
- The assistant streams its answer to the terminal. When the model requests a tool, Python runs it, sends the result back to the model, and continues the conversation.
- The available tools are in `tools.py`: get the current time, look up a city's weather through wttr.in, and return the configured user city (`Agra`).
- `MAX_STEPS` in `ai_assistant.py` limits each user question to five model rounds by default.

For example, asking `What is the weather in Pune?` can make the model request `get_city_weather` with `Pune`, run the Python function, and then stream a reply based on the tool result.

## Setup and run

1. Install the project requirements and the two packages currently imported by the code but missing from `requirements.txt`:

   ```bash
   python -m pip install -r requirements.txt
   python -m pip install python-dotenv numpy
   ```

2. Make sure Ollama is running and the `qwen3:4b` model is available to it.

3. Create a local `.env` file in the project root. This file is ignored by Git. Set the variables used by the scripts:

   | Variable | Used for |
   | --- | --- |
   | `BASE_URL` | Base URL of the OpenAI-compatible model API. |
   | `API_KEY` | API key or required placeholder for that API. Keep any real key in `.env`. |
   | `MODEL` | Chat model name; this project uses `qwen3:4b`. |
   | `EMBEDDING_MODEL` | A model available through the same API that supports embeddings. |
   | `KB_FOLDER` | Folder containing the `.txt` knowledge-base files, currently `knowledge_base`. |
   | `VECTOR_STORE_FILE` | JSON file used by the chunk-search experiment, currently `knowledge_base/vector_store.json`. |
   | `DEBUG` | Set to a non-empty value to print tool-call and step logs. |

4. Start the assistant from the project root:

   ```bash
   python ai_assistant.py
   ```

   Type a question at the prompt. Enter `exit`, `quit`, `bye`, or `goodbye` to stop.

## Document search experiments

The files `doc_search.py` and `Code_Snippets/chunk_search.py` explore semantic search using embeddings and cosine similarity. They are standalone scripts and are **not wired into the command-line assistant as tools yet**.

- `doc_search.py` embeds each `.txt` file in `knowledge_base` as a whole and prints the top three matches for a sample question.
- `Code_Snippets/chunk_search.py` splits documents at blank lines, embeds each chunk, and searches for a sample question. It saves the chunks and vectors in `knowledge_base/vector_store.json`, then reuses that file on later runs.
- The other files in `Code_Snippets` are small experiments for streamed responses, streamed tool calls, embeddings, and similarity calculations.

Run the chunk-search experiment from the project root with:

```bash
python Code_Snippets/chunk_search.py
```

The sample knowledge base contains fictional company material about HR, leave, hiring, medical policy, travel expenses, technical practices, and an incident review.

## `MAX_STEPS`

`MAX_STEPS` is the maximum number of model requests for one user question. A plain answer may use one round. A tool-based answer often uses one round to request a tool and another to read its result and respond. A single round can request more than one tool.

Change the constant near the top of `ai_assistant.py` to adjust the limit:

```python
MAX_STEPS = 5
```

For example, `MAX_STEPS = 3` allows at most three model rounds per question. A larger value allows longer tool-call chains and can use more time and tokens. If a tool is requested on the last allowed round, the tool runs, but the model gets no further round to use its result; the program prints `Sorry, I could not finish this within the step limit`.

## Current limitations

- Every model round adds latency and token use. Tool calls can add further rounds.
- The step cap prevents an unbounded tool-call loop, but complex requests can still hit the cap before the model gives its final response.
- The small model may struggle with multi-step planning and call tools in the wrong order.
- Model output is non-deterministic, which can make failures difficult to reproduce and debug.
- Prompt injection in user input, and in retrieved content if document search is connected later, could influence model behavior. The project does not yet add dedicated prompt-injection defenses.
- The document search uses simple blank-line chunking and cosine similarity. The saved vector store is reused whenever it exists, so edits to knowledge-base files are not automatically reflected in that cached store.
- Tool error handling and conversation-history handling are still basic; in particular, the assistant's final streamed answer is printed but is not appended to the message history for later turns.
