# keyword_model.py
# Author: Aidan Steinberg


class KeywordModel:
    """A stand-in model that decides with keyword rules."""

    def decide(self, instructions, history, tools):
        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        if "reservation" in text or "booking" in text:
            return {
                "tool": "look_up_reservation",
                "arguments": {"reservation_id": last["content"]},
            }

        if any(
            word in text
            for word in (
                "menu",
                "price",
                "cost",
                "burger",
                "steak",
                "wings",
                "chicken",
                "salad",
                "nachos",
                "fries",
                "brownie",
                "available",
            )
        ):
            return {
                "tool": "look_up_menu_item",
                "arguments": {"name": last["content"]},
            }

        if "hello" in text or "hi" == text:
            return {"text": "Welcome to Aidan's Bar and Grill!"}

        return {"text": "I can help with menu items and existing reservations."}
