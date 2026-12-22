
import ollama

MODEL = "qwen2.5:7b"


# 1. Define a real Python function
def get_sales_summary(year: int):
    """Return sales information for a specific year."""
    return {
        "year": year,
        "total_sales": 718656.70,
        "total_orders": 1647,
        "total_quantity": 12231
    }


# 2. Define the tool schema
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_sales_summary",
            "description": "Get sales summary for a specific year.",
            "parameters": {
                "type": "object",
                "properties": {
                    "year": {
                        "type": "integer",
                        "description": "The year to analyse."
                    }
                },
                "required": ["year"]
            }
        }
    }
]


# 3. Send a question to Qwen2.5
messages = [
    {
        "role": "user",
        "content": (
            "What were the total sales in 2026? "
            "Use the sales function."
        )
    }
]

print("Sending question to Qwen2.5...")

response = ollama.chat(
    model=MODEL,
    messages=messages,
    tools=tools
)

message = response.message


# 4. Execute the function if the model requests it
if message.tool_calls:

    messages.append(message)

    for tool_call in message.tool_calls:

        function_name = tool_call.function.name
        arguments = tool_call.function.arguments

        print("\nFunction called:", function_name)
        print("Arguments:", arguments)

        if function_name == "get_sales_summary":
            result = get_sales_summary(**arguments)
        else:
            result = {"error": "Unknown function"}

        print("Function result:", result)

        messages.append({
            "role": "tool",
            "name": function_name,
            "content": str(result)
        })


    # 5. Send the function result back to the AI
    final_response = ollama.chat(
        model=MODEL,
        messages=messages
    )

    print("\nAI final answer:")
    print(final_response.message.content)

else:
    print("\nThe model did not call a function.")
    print("Model response:", message.content)
