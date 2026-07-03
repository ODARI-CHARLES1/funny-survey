"""
Funny Survey 💜 - A playful Flask survey app.

Routes:
    GET  /         -> renders the survey form (index.html)
    POST /submit    -> saves the submitted answer to answers.txt, redirects to /thank-you
    GET  /thank-you -> a simple thank-you page
    GET  /admin     -> renders a dashboard listing all responses from answers.txt
"""

import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Path to the file where survey responses are stored.
ANSWERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "answers.txt")

# Delimiter used to separate fields within a single response line.
FIELD_SEPARATOR = " | "


def ensure_answers_file_exists():
    """Create answers.txt if it doesn't already exist."""
    if not os.path.exists(ANSWERS_FILE):
        with open(ANSWERS_FILE, "w", encoding="utf-8") as f:
            # Write a header line for readability (optional, purely cosmetic).
            f.write("Name | Nickname | Date of Birth | Answer | Timestamp\n")


def parse_answers_file():
    """
    Read answers.txt and parse each response line into a dictionary.
    Returns a list of dicts: [{name, nickname, dob, answer, timestamp}, ...]
    Skips the header line and any malformed lines.
    """
    responses = []

    if not os.path.exists(ANSWERS_FILE):
        return responses

    with open(ANSWERS_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        # Skip empty lines or the header line.
        if not line or line.startswith("Name | Nickname"):
            continue

        parts = line.split(FIELD_SEPARATOR)
        if len(parts) == 5:
            responses.append({
                "name": parts[0],
                "nickname": parts[1],
                "dob": parts[2],
                "answer": parts[3],
                "timestamp": parts[4],
            })

    return responses


@app.route("/")
def index():
    """Serve the main survey page."""
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    """
    Handle survey submission.
    Grabs form fields, appends a formatted line to answers.txt,
    then redirects the user to the thank-you page.
    """
    # Grab form data safely, defaulting to empty string if missing.
    name = request.form.get("name", "").strip()
    nickname = request.form.get("nickname", "").strip()
    dob = request.form.get("dob", "").strip()
    answer = request.form.get("answer", "").strip()

    # Timestamp of submission.
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Make sure the answers file exists before writing to it.
    ensure_answers_file_exists()

    # Append (not overwrite!) the new response as a single line.
    with open(ANSWERS_FILE, "a", encoding="utf-8") as f:
        line = FIELD_SEPARATOR.join([name, nickname, dob, answer, timestamp])
        f.write(line + "\n")

    return redirect(url_for("thank_you"))


@app.route("/thank-you")
def thank_you():
    """Simple thank-you confirmation page after submission."""
    return render_template("thank_you.html")


@app.route("/admin")
def admin():
    """Admin dashboard: displays every response stored in answers.txt."""
    responses = parse_answers_file()
    # Show most recent responses first.
    responses.reverse()
    return render_template("admin.html", responses=responses)


if __name__ == "__main__":
    # Make sure answers.txt exists when the app starts.
    ensure_answers_file_exists()
    app.run(debug=True)