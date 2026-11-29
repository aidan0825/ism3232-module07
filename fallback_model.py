# fallback_model.py
# Author: Aidan Steinberg


class FallbackModel:
    """Try the main model first, then use a backup if needed."""

    def __init__(self, first, second):
        """Save the primary and backup models."""
        # Save the primary model.
        self.first = first

        # Save the backup model.
        self.second = second

    def decide(self, instructions, history, tools):
        """Use the backup model if the first model returns None."""
        # Ask the primary model for a decision.
        decision = self.first.decide(instructions, history, tools)

        # Switch to the backup if the first model fails.
        if decision is None:
            return self.second.decide(instructions, history, tools)

        # Return the primary model's decision.
        return decision
