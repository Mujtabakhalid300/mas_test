from langchain_core.tools import tool
import json

# --- Dummy Database ---
USERS_DB = [
    {"id": 1, "name": "Alice Smith", "email": "alice@example.com", "role": "admin"},
    {"id": 2, "name": "Bob Jones", "email": "bob@example.com", "role": "customer"},
    {"id": 3, "name": "Charlie Brown", "email": "charlie@example.com", "role": "customer"},
    {"id": 4, "name": "Diana Prince", "email": "diana@example.com", "role": "vip"},
    {"id": 5, "name": "Evan Wright", "email": "evan@example.com", "role": "customer"},
]

ORDERS_DB = [
    {"order_id": 101, "user_id": 1, "item": "Laptop", "amount": 1200.00, "status": "Shipped"},
    {"order_id": 102, "user_id": 2, "item": "Mouse", "amount": 25.00, "status": "Delivered"},
    {"order_id": 103, "user_id": 1, "item": "Monitor", "amount": 300.00, "status": "Processing"},
    {"order_id": 104, "user_id": 3, "item": "Keyboard", "amount": 100.00, "status": "Shipped"},
    {"order_id": 105, "user_id": 4, "item": "Tablet", "amount": 500.00, "status": "Cancelled"},
]

# --- Users Tools ---

@tool
def get_all_users():
    """Retrieve a list of all users from the database. Use strictly when asked for 'all users'."""
    return json.dumps(USERS_DB, indent=2)

@tool
def get_user_by_name(name: str):
    """Retrieve details for a specific user by their name (fuzzy match)."""
    results = [u for u in USERS_DB if name.lower() in u["name"].lower()]
    if not results:
        return "No user found with that name."
    return json.dumps(results, indent=2)

@tool
def get_user_by_id(user_id: int):
    """Retrieve details for a specific user by their numerical ID."""
    results = [u for u in USERS_DB if u["id"] == user_id]
    if not results:
        return "No user found with that ID."
    return json.dumps(results[0], indent=2)

# --- Orders Tools ---

@tool
def get_orders_by_user_id(user_id: int):
    """Retrieve all orders belonging to a specific user ID."""
    results = [o for o in ORDERS_DB if o["user_id"] == user_id]
    if not results:
        return f"No orders found for user_id {user_id}."
    return json.dumps(results, indent=2)

@tool
def get_order_details(order_id: int):
    """Retrieve details of a specific order by its order ID."""
    results = [o for o in ORDERS_DB if o["order_id"] == order_id]
    if not results:
        return "Order not found."
    return json.dumps(results[0], indent=2)
