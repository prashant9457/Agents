# standard library imports
import os

# third party imports
from openai import OpenAI
from dotenv import load_dotenv

# local modules
from tools import TOOLS, run_tool
from Utilities.utilities import log


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key=os.getenv("API_KEY")
)

messages = []

#safety limit: the max number of model rounds for ONE user question
MAX_STEPS = 5

messages.append({
    "role" : "system",
    "content": "You are a Software Developer trying to help other developer keep your responses short (not exceeding 100 words), and act humbly"
})

#chat loop start
while True : 

    user_input = input("\n👦 PRASHANT: ")

    if user_input.lower() in ["exit","quit", "bye", "goodbye"]:
        break

    messages.append(
        {
            "role":"user",
            "content": user_input
        }
    )
    #chained tool calling
    for step in range(MAX_STEPS):

        stream = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages = messages,
            tools=TOOLS,
            stream=True,
        )
        
        msg = stream.choices[0].delta.content 

        if not msg.tool_calls: 
            break

        log(f"Step {step+1}: Model requested: {len(msg.tool_calls)} tool calls")
        messages.append(msg)

        #call each tool and append the response to messages
        for tool_call in msg.tool_calls: 
            result = run_tool(tool_call)
            messages.append({ 
                "role": "tool",
                "tool_id": tool_call.id,
                "content": str(result)
            })
    else:
        # Ran out of steps: The model never gave the final answer
        fallback = "Sorry, I could not finish this within the step limit"
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        print("🤖 Assistant: " + fallback)
        continue

    messages.append({
        "role": "assistant",
        "content": msg.content
    })

    print("🤖 Assistant: " + (msg.content or "") )


