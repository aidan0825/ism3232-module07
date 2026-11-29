# fake_model.py
# Author: Aidan Steinberg


class FakeModel:
    """A model for tests. It plays back a list of decisions, one per call."""

    def __init__(self, decisions):
        """Store the decisions to play back, in order."""
        # Save the list of responses for testing.
        self.decisions = decisions

        # Track how many decisions have been used.
        self.calls = 0

    def decide(self, instructions, history, tools):
        """Return the next decision in the list."""
        # Get the next decision from the saved list.
        decision = self.decisions[self.calls]

        # Move the counter forward for the next call.
        self.calls += 1

        # Return the selected decision.
        return decision
