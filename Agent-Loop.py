import ollama
import json
from duckduckgo_search import DDGS



# ---- TOOL DEFINITIONS ----

def web_search(query: str) -> str:
    """Search the web using DuckDuckGo and return the top results."""
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=4))
    if not results:
        return "No results found."
    return "\n\n".join(
        f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}"
        for r in results
    )
    
def calculate(expression: str) -> str:
    """Evaluate a mathematical expression and return the result."""
    try:
        # WARNING: Using eval can be dangerous. In production, consider using a safe math parser.
        result = eval(expression, {"__builtins__": {}},{})
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {e}"

def read_file(path: str) -> str:
    """Read the contents of a file and return it as a string."""
    try:
        with open(path, 'r') as f:
            return f.read() 
    except Exception as e:
        return f"Error reading file: {e}"


# Map tool names to their corresponding functions
TOOLS = {
    "web_search": web_search,
    "calculate": calculate,
    "read_file": read_file
}

# Descriptions for the tools to be provided to the model
TOOL_DESCRIPTIONS = """
You have access to the following tools that can assist you in answering questions. To use a tool, responsd with a JSON block:
{
    "tool": "tool_name",
    "input": "input for the tool"
}

Available Tools:
    - web_search(query): Search the web for information related to the query
    - calculate(expression): Evaluate a mathematical expression and return the result
    - read_file(path): Read the contents of a file given its path

When you have enough information to answer the user's question, respond normally in plain text without a JSON block.

"""

# ---- AGENT LOOP ----

def run_agent(task:str, max_steps: int = 8) -> str:
    """Run the agent loop for a given task."""
    messages = [
        {"role": "system", "content": TOOL_DESCRIPTIONS},
        {"role": "user", "content": task}
    ]
    
    for step in range(max_steps):
        print(f"\n--- Step {step + 1} ---")
        
        response = ollama.chat(model="gemma3:4b", messages=messages)
        print(f"Raw Model Response: {response}")
        print(f"Model Response (raw message): {response['message']}" )
        content = response["message"]["content"].strip()
        print(f"Agent Model Response:{content}")
        
        # Check if the response contains a tool call
        try:  
            # Handle cases where the model wraps JSON in markdown
            if "```" in content:
                content_clean = content.split("```")[1].strip()  # Extract the JSON part
                if content_clean.startswith("json"):
                    content_clean = content_clean[4:].strip()  # Remove 'json' prefix if present
            else:
                content_clean = content
            
            tool_call = json.loads(content_clean)
            tool_name = tool_call.get("tool")
            tool_input = tool_call.get("input")
            
            if tool_name not in TOOLS:
                messages.append({"role": "assistant", "content": content})  # Add the model's response to the conversation
                messages.append({"role": "user", "content": f"Tool Call: '{tool_name} ' does not exist."})  # Log the tool call
                continue
            
            print(f" → Calling tool: {tool_name}({tool_input!r})")
            result = TOOLS[tool_name](tool_input)
            print(f" -> Tool result: {result[:200]}...")  # Print a snippet of the result
            
            # Feed resul back to the conversation
            messages.append({"role": "assistant", "content": content})  # Add the model's response to the conversation
            messages.append({"role": "user", "content": f"Tool Result:\n {result}"})  # Add the tool result to the conversation
        
        except (json.JSONDecodeError,KeyError):
            # If no tool call, assume it's a final answer
            print(" -> No tool call detected, assuming final answer.")
            return content
        
    return "Max steps reached without a final answer."


if __name__ == "__main__":
    while True:
        task = input("\nEnter a task for the agent (or 'exit' to quit): ").strip()
        if task.lower() == 'exit':
            break
        answer = run_agent(task)
        print(f"\nFinal Answer:\n{answer}")