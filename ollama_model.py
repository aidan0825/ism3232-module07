# ollama_model.py
# Author: Aidan Steinberg

from ollama import ResponseError, chat

MAX_MESSAGES = 20


class OllamaModel:
    """A real AI model that runs on this computer through Ollama."""

    def __init__(self, model_name):
        """Remember which model to ask."""
        # Save the name of the model being used.
        self.model_name = model_name

    def reply(self, instructions, history):
        """Send instructions and conversation history to the model."""
        # Start with the system instructions.
        messages = [{"role": "system", "content": instructions}]

        # Add previous conversation messages.
        messages = messages + history

        # Try connecting to Ollama.
        try:
            response = chat(model=self.model_name, messages=messages)
        except ConnectionError:
            return None
        except ResponseError:
            return None

        # Return the model's response.
        return response.message.content

    def decide(self, instructions, history, tools):
        """Send the conversation and tools. Return a reply or tool request."""
        # Begin with the chatbot's instructions.
        messages = [{"role": "system", "content": instructions}]

        # Add conversation history and convert tool messages.
        for message in history[-MAX_MESSAGES:]:
            if message["role"] == "tool":
                messages = messages + self.tool_messages(message)
            else:
                messages.append(message)

        # Ask Ollama to choose an answer or tool.
        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                tools=tools,
            )
        except ConnectionError:
            return None
        except ResponseError:
            return None

        # If Ollama requests a tool, return the tool information.
        if response.message.tool_calls:
            call = response.message.tool_calls[0]
            return {
                "tool": call.function.name,
                "arguments": call.function.arguments,
            }

        # Otherwise return its normal text response.
        return {"text": response.message.content}

    def tool_messages(self, message):
        """Turn one tool entry into the two messages Ollama expects."""
        # Get the tool name and its arguments.
        name = message["tool_name"]
        request = {
            "function": {
                "name": name,
                "arguments": message["arguments"],
            }
        }

        # Return the tool request and the tool's result.
        return [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [request],
            },
            {
                "role": "tool",
                "tool_name": name,
                "content": message["content"],
            },
        ]
