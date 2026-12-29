import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

stream = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role": "system",
            "content": "You are a helpful assistant. Respond in not more than 100 words do not print number of words"
        },
        {
            "role": "user",
            "content": "Hello, tell me the weather of Agra?"
        }
    ],
    stream=True,
    tools=TOOLS
)

full_response = ""

for chunk in stream:
    if not chunk.choices:
        continue

    delta = chunk.choices[0].delta
    if delta.tool_calls:
        print(delta.tool_calls, end="" , flush=True)
