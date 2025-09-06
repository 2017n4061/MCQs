import random
import gradio as gr

# Define a pool of math questions with correct answers
questions = [
    {"question": "What is 5 + 7?", "answer": "12"},
    {"question": "What is 9 - 4?", "answer": "5"},
    {"question": "What is 6 * 3?", "answer": "18"},
    {"question": "What is 15 / 3?", "answer": "5"},
    {"question": "What is the square root of 81?", "answer": "9"},
    {"question": "Solve for x: 2x + 3 = 7", "answer": "2"},
    {"question": "What is 7^2?", "answer": "49"},
    {"question": "If a die is rolled, probability of getting 4? (as fraction)", "answer": "1/6"},
    {"question": "What is 25% of 200?", "answer": "50"},
    {"question": "Simplify: 3(2 + 4)", "answer": "18"},
]


def generate_options(correct_answer):
    """Generate 3 random wrong answers and shuffle with the correct one."""
    options = {correct_answer}

    # Try generating wrong answers (numbers or small variations)
    while len(options) < 4:
        if correct_answer.isdigit():
            options.add(str(int(correct_answer) + random.randint(-5, 5)))
        else:
            # For non-numeric answers (like '1/6'), just add some distractors
            distractors = ["1/2", "1/4", "1/3", "2/3", "3/4"]
            options.add(random.choice(distractors))
    return list(options)


def new_question():
    """Pick a random question and return it with options."""
    q = random.choice(questions)
    options = generate_options(q["answer"])
    random.shuffle(options)
    return {"question": q["question"], "answer": q["answer"], "options": options}


def check_answer(user_choice, state):
    """Check user's choice and update score."""
    score, total_attempts, current_question = state

    total_attempts += 1
    if user_choice == current_question["answer"]:
        score += 1
        result = "✅ Correct!"
    else:
        result = f"❌ Wrong! Correct answer: {current_question['answer']}"

    accuracy = round((score / total_attempts) * 100, 2)

    # Pick next question
    next_q = new_question()
    new_state = (score, total_attempts, next_q)

    return (
        result,
        f"Score: {score}/{total_attempts} (Accuracy: {accuracy}%)",
        next_q["question"],
        gr.update(choices=next_q["options"], value=None),
        new_state,
    )


def start_quiz():
    """Initialize quiz state for a new user."""
    first_q = new_question()
    return first_q["question"], gr.update(choices=first_q["options"], value=None), (0, 0, first_q)


# Build Gradio app
with gr.Blocks() as demo:
    gr.Markdown("## 🧮 Math Quiz App (MCQs) \\nEach user has their own score session!")

    question_box = gr.Textbox(label="Question", interactive=False)
    options_radio = gr.Radio(label="Choose your answer", choices=[])

    submit_btn = gr.Button("Submit Answer")

    result_output = gr.Textbox(label="Result", interactive=False)
    score_output = gr.Textbox(label="Score", interactive=False)

    # Hidden state (per user session)
    state = gr.State()

    # Initialize quiz
    demo.load(fn=start_quiz, outputs=[question_box, options_radio, state])

    # Handle answer submission
    submit_btn.click(
        fn=check_answer,
        inputs=[options_radio, state],
        outputs=[result_output, score_output, question_box, options_radio, state],
    )

if __name__ == "__main__":
    demo.launch()
