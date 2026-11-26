import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from tools import FUNCTIONS, TOOLS, load_menu, load_orders

load_dotenv()
MODEL = "openai/gpt-oss-120b"

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

SYSTEM = {
    "role": "system",
    "content": "Tum ek restaurant order agent ho. Roman Urdu mein sirf 1-2 chhote "
               "jawab do, kuch repeat mat karo. Qeemat hamesha 'Rs.' mein likho, "
               "kabhi rupee ka symbol mat likho. "
               "Price ya order ke liye hamesha tools use karo.",
}

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions = {}  # har user ki chat alag


class ChatIn(BaseModel):
    session_id: str
    message: str


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/menu")
def menu():
    return load_menu()


@app.get("/orders")
def orders():
    return load_orders()


@app.post("/chat")
def chat(body: ChatIn):
    msgs = sessions.setdefault(body.session_id, [dict(SYSTEM)])
    msgs.append({"role": "user", "content": body.message})
    used = []

    while True:
        res = client.chat.completions.create(model=MODEL, messages=msgs, tools=TOOLS)
        msg = res.choices[0].message
        msgs.append(msg)

        if not msg.tool_calls:
            return {"reply": msg.content, "tools": used}

        for call in msg.tool_calls:
            try:
                args = json.loads(call.function.arguments or "{}")
                result = FUNCTIONS[call.function.name](**args)
            except Exception as e:
                result = f"Error: {e}"
            used.append(call.function.name)
            msgs.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})