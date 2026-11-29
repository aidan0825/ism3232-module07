# agent.py
# Author: Aidan Steinberg

# Allergy and payment questions must go to restaurant staff.
HANDOFF_WORDS = ["allergy", "allergic", "allergies", "payment", "card", "cvv"]

# Stop the model after three tool requests.
MAX_TOOL_ROUNDS = 3


class SupportChatbot:
    """A support chatbot. The model decides. The toolbox checks every tool request."""

    def __init__(self, name, instructions, tools, model):
        """Set up the chatbot with its tools, model, and history."""
        # Save the chatbot's settings and start an empty history.
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Record the user's message, choose a reply, and return it."""
        # Add the customer's message to the conversation.
        if self.needs_human(user_message.lower()):
            self.history.append(
                {"role": "user", "content": "[Staff assistance required]"}
            )
        else:
            self.history.append({"role": "user", "content": user_message})

        # Generate the chatbot's response.
        reply = self.choose_reply(user_message)

        # Save the chatbot's answer in the history.
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def choose_reply(self, user_message):
        """Pass allergy and payment questions to restaurant staff. Send everything else to the model."""
        # Check whether a human needs to handle the request.
        if self.needs_human(user_message.lower()):
            return "I can't help with that here. I'm passing you to a human agent."

        # Otherwise, let the model decide how to respond.
        return self.model_reply()

    def needs_human(self, text):
        """Return True if the message needs a human agent."""
        # Check for words that require a handoff.
        for word in HANDOFF_WORDS:
            if word in text:
                return True
        return False

    def model_reply(self):
        """Ask the model, run its tools, and stop after a limited number of rounds."""
        rounds = 0

        # Allow no more than three tool requests.
        while rounds < MAX_TOOL_ROUNDS:
            # Give the model a list of available tools.
            tool_list = self.tools.tool_list()

            # Ask the model to decide what to do.
            decision = self.model.decide(self.instructions, self.history, tool_list)

            # Handle a model that is unavailable.
            if decision is None:
                return "Sorry, I can't answer that right now. Please try again in a moment."

            # Return a normal text response if the model provided one.
            if "text" in decision:
                return decision["text"]

            # Read the tool name and arguments.
            name = decision["tool"]
            arguments = decision["arguments"]

            # Run the tool through the safety checks.
            result = self.tools.run(name, arguments, self.history)

            # Record what the tool did.
            self.history.append(
                {
                    "role": "tool",
                    "tool_name": name,
                    "arguments": arguments,
                    "content": result,
                }
            )

            # Increase the number of tool rounds.
            rounds += 1

        # Send the customer to a human if the loop cannot finish.
        return "Sorry, I couldn't finish that. I'm passing you to a human agent."

    def count_user_messages(self):
        """Return how many messages the customer has sent."""
        count = 0

        # Count only messages written by the customer.
        for message in self.history:
            if message["role"] == "user":
                count += 1

        return count
