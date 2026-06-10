from aiogram.fsm.state import State, StatesGroup


class QuizStates(StatesGroup):
    answering = State()


class FeedbackStates(StatesGroup):
    waiting_for_rating = State()
    waiting_for_text = State()
