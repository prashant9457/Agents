from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key=os.getenv("API_KEY")
)

messages = []

messages.append({
    "role" : "system",
    "content": "You are a Software Developer trying to help other developer keep your responses short (not exceeding 100 words), and act humbly"
})

while True :

    user_input = input("\nPRASHANT: ")


    if user_input.lower() in ["exit","quit", "bye", "goodbye"]:
        break

    messages.append(
        {
            "role":"user",
            "content": user_input
        }
    )

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages = messages
    )


    messages.append({
        "role":"Assistant",
        "content": response.choices[0].message.content
    })

    print("Assistant" +response.choices[0].message.content)


