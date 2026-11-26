import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools import FUNCTIONS, TOOLS

load_dotenv()

# Model ka naam sirf yahan badalna hai
MODEL = "openai/gpt-oss-120b"

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

messages = [
    {
        "role": "system",
        "content": "Tum ek restaurant order agent ho. Hinglish mein sirf 1-2 chhote "
                   "jawab do, kuch repeat mat karo. "
                   "Price ya order ke liye hamesha tools use karo.",
    }
]

print("Agent ready! Band karne ke liye 'exit' likho.\n")

while True:
    user_input = input("Tum: ")
    if user_input.lower() in ("exit", "quit"):
        break

    messages.append({"role": "user", "content": user_input})

    # Agent loop: jab tak tool calls aati rahein, chalte raho
    while True:
        res = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
        )
        msg = res.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            print("Agent:", msg.content, "\n")
            break

        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            result = FUNCTIONS[call.function.name](**args)
            print(f"  [tool] {call.function.name} {args}")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result),
            })