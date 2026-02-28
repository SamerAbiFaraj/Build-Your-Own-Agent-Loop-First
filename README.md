# Agent Loop Example

This repository demonstrates a simple agent loop using the `ollama` package and a local `gemma3:4b` model. The agent is capable of calling three tools:

- **web_search**: Performs a DuckDuckGo search and returns top results.
- **calculate**: Evaluates a mathematical expression using Python's `eval`.
- **read_file**: Reads the contents of a local file.

The agent reads instructions from the user, delegates work to the model, and handles any tool invocations by the model. It continues iterating until the model returns a plain-text response (i.e. not a tool request) or the maximum number of steps is reached.

## Prerequisites

- Python 3.10 or later
- Windows (tested on Windows 11; should work on macOS/Linux as well)
- `ollama` installed and configured with the `gemma3:4b` model available locally
- Network access for DuckDuckGo searches

## Installation

1. **Clone or download** this repository to your local machine.
2. **Create and activate** a Python virtual environment (recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1  # PowerShell
   # or
   .\.venv\Scripts\activate.bat  # Command Prompt
   ```
3. **Install dependencies** using `pip`:
   ```powershell
   pip install -r requirements.txt
   ```
   > If you don't have a `requirements.txt`, simply install the packages directly:
   > ```powershell
   > pip install ollama duckduckgo_search
   > ```
4. **Ensure the Ollama model** is available:
   ```powershell
   ollama pull gemma3:4b
   ```

## Usage

1. Open a terminal in the project directory.
2. Activate your virtual environment if not already active.
3. Run the agent script:
   ```powershell
   python Agent-Loop.py
   ```
4. When prompted, type a task or question for the agent. For example:
   - `What is the population of Japan?`
   - `Calculate 15 * (3 + 2)`
   - `Read the file README.md`
5. The agent will print each step of its reasoning, including tool calls and results. It will finally print a `Final Answer` when done.
6. Type `exit` to quit the loop.

## How the Code Works

1. **Tool Definitions** – Functions for `web_search`, `calculate`, and `read_file` are defined. They return strings and catch errors where appropriate.
2. **TOOL_MAP** – Tools and descriptions are organized in dictionaries for model consumption.
3. **run_agent()** – Main loop that sends messages to the Ollama model, checks for JSON tool calls, executes tools, and feeds results back until a final answer is produced.
4. **Entry Point** – A simple REPL lets the user enter tasks repeatedly.

## Extending the Agent

- Add more tools by defining a function and registering it in the `TOOLS` dictionary.
- Improve parsing of the model's output to handle more complex JSON or structured responses.
- Replace `eval` in `calculate` with a safer expression parser.

## License

This example is provided for educational purposes. Use it freely under the MIT License.
