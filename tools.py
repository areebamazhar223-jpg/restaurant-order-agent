import json
import os
from datetime import datetime

BASE = os.path.dirname(__file__)
MENU_FILE = os.path.join(BASE, "menu.json")
ORDERS_FILE = os.path.join(BASE, "orders.json")


def load_menu():
    # Har baar file dobara padhte hain, taake menu badlo to restart na karna pade
    with open(MENU_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_orders():
    # Agar file nahi hai ya khali hai to khali list do
    if not os.path.exists(ORDERS_FILE):
        return []
    try:
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


def save_order(order):
    orders = load_orders()
    orders.append(order)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2, ensure_ascii=False)


def get_menu():
    menu = load_menu()
    return ", ".join(f"{name}: {price} rupees" for name, price in menu.items())


def get_price(item):
    price = load_menu().get(item.lower())
    if price is None:
        return "Ye item menu mein nahi hai"
    return f"{item} ki price {price} rupees hai"


def place_order(item, qty):
    price = load_menu().get(item.lower())
    if price is None:
        return "Ye item menu mein nahi hai"
    if qty < 1:
        return "Quantity kam az kam 1 honi chahiye"

    total = price * qty
    order = {
        "id": len(load_orders()) + 1,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "item": item.lower(),
        "qty": qty,
        "total": total,
    }
    save_order(order)
    return f"Order #{order['id']} confirm: {qty} x {item}, total {total} rupees"


FUNCTIONS = {
    "get_menu": get_menu,
    "get_price": get_price,
    "place_order": place_order,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_menu",
            "description": "Poora menu aur prices dikhata hai",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_price",
            "description": "Menu item ki price batata hai",
            "parameters": {
                "type": "object",
                "properties": {"item": {"type": "string"}},
                "required": ["item"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "place_order",
            "description": "Customer ka order place karta hai, save karta hai aur total batata hai",
            "parameters": {
                "type": "object",
                "properties": {
                    "item": {"type": "string"},
                    "qty": {"type": "integer"},
                },
                "required": ["item", "qty"],
            },
        },
    },
]