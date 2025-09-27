
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if not current_question_id:
        bot_responses.append(BOT_WELCOME_MESSAGE)

    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    '''
    question = PYTHON_QUESTION_LIST[current_question_id]
    answer_options = question["options"]

    
    if answer not in answer_options:
        return False, f"Invalid answer. Please choose one of: {', '.join(answer_options)}"
    
    answers = session.get("answers", {})
    answers[current_question_id] = answer
    session["answers"] = answers

    return True, ""


def get_next_question(current_question_id):
    '''
    Fetches the next question from the PYTHON_QUESTION_LIST based on the current_question_id.
    '''
    next_question_id = current_question_id + 1
    if next_question_id >= len(PYTHON_QUESTION_LIST):
        return None, None
    question = PYTHON_QUESTION_LIST[next_question_id]
    question_text = f"Q{next_question_id + 1}. {question['question_text']}\nOptions: {', '.join(question['options'])}"
    
    return question_text, next_question_id


def generate_final_response(session):
    '''
    Creates a final result message including a score based on the answers
    by the user for questions in the PYTHON_QUESTION_LIST.
    '''
    answers = session.get("answers", {})
    score = 0

    for qid, question in enumerate(PYTHON_QUESTION_LIST):
        user_answer = answers.get(qid)
        if user_answer == question["answer"]:
            score += 1

    total_questions = len(PYTHON_QUESTION_LIST)
    return f"Quiz completed!\nYour final score is {score}/{total_questions}."