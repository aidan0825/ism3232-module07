import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import RestaurantTools


class SilentModel:
    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Bobby", "Be friendly.", RestaurantTools(db_file), model)


def ask_for_tool(name, arguments):
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "look_up_reservation",
                {"reservation_id": "R101"},
            ),
            {"text": "Your reservation is confirmed."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Check my reservation R101")
    assert "confirmed" in bot.history[1]["content"]


def test_made_up_date_never_reaches_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_reservation_change",
                {
                    "reservation_id": "R101",
                    "new_reservation_date": "2026-12-10",
                    "new_reservation_time": "18:00",
                },
            ),
            {"text": "What date and time would you prefer?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change reservation R101")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_allergy_requires_human_handoff(tmp_path):
    bot = make_bot(tmp_path, SilentModel())
    reply = bot.respond("I have a severe peanut allergy")
    assert "human agent" in reply


def test_keyword_model_looks_up_menu(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    reply = bot.respond("How much is the Classic Burger?")
    assert "$15.99" in reply


def test_fallback_model_works_without_ollama(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Check reservation R101")
    assert "confirmed" in reply
