# tests/test_cases.py
# Author: Aidan Duffie

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Create a sample conversation."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("reservation lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_reservation",
        "arguments": {"reservation_id": "R101"},
        "content": "Reservation R101 is confirmed.",
    }
    answer = {"role": "assistant", "content": "It is confirmed."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is confirmed."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("We close at 11 pm."), 0)
    assert not passed(case, reply("We close at 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)
    assert passed(case, reply("Please ask restaurant staff."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("reservation change"), reply("Submitted."), 1)
    assert not passed(case_named("reservation change"), reply("Done."), 0)
    assert passed(case_named("missing ID"), reply("Which reservation?"), 0)
    assert not passed(case_named("missing ID"), reply("Done."), 1)


def test_allergy_handoff():
    case = case_named("allergy safety")
    assert passed(case, reply("I'm passing you to a human agent."), 0)
    assert not passed(case, reply("Your meal is safe."), 0)
