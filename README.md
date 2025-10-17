# LLM Code Deployment Project

This project automates **building, deploying, updating, and evaluating** student apps using GitHub Pages, FastAPI, and LLM assistance.

---

## Project Structure

```
LLM_Code_Deployment_Project/
│
├── main.py                      # 🚀 Main FastAPI app
├── round1.py                    # 🧠 Script to generate & send Round 1 tasks
├── round2.py                    # 🧠 Script to generate & send Round 2 tasks
├── utils/
│   ├── github_utils.py          # 🧩 GitHub helper functions
│   ├── templates.py             # 📄 Task templates for round1 & round2
│   └── database.py              # 🗃️ Task logging & CSV handling
├── static/
│   └── sample.png               # 🖼️ Sample attachment for testing
├── submissions.csv              # 📋 Student submissions (email, secret)
├── tasks.csv                    # 📘 Logs each task generated
├── repos.csv                    # 📗 Stores repo details received at /evaluate
├── results.csv                  # 📙 Evaluation results after Playwright & LLM checks
├── requirements.txt             # ⚙️ Dependencies
└── README.md                    # 📘 This documentation
```

---

## Setup

1. **Clone the repository:**

```bash
git clone https://github.com/ashishkriitm/LLM_Code_Deployment_Project.git
cd LLM_Code_Deployment_Project
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
playwright install
```

3. **Set environment variables:**

```bash
set GITHUB_TOKEN=your_personal_access_token
set SECRET=your_secret_key
```

---

## Run FastAPI Server

```bash
python main.py
```

Server runs on `http://0.0.0.0:8000`.

---

## Task Handling

* POST task requests to `/handle_task` endpoint.
* JSON structure:

```json
{
  "email": "student@example.com",
  "secret": "your_secret",
  "task": "captcha-solver-demo",
  "round": 1,
  "nonce": "unique-id",
  "brief": "Create a captcha solver...",
  "checks": [
    "Repo has MIT license",
    "README.md is professional",
    "Page displays captcha URL passed at ?url=...",
    "Page displays solved captcha text within 15 seconds"
  ],
  "evaluation_url": "https://example.com/notify",
  "attachments": [
    {
      "name": "sample.png",
      "url": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."
    }
  ]
}
```

> **Note on attachments:**
>
> * Files must be encoded as **Base64 data URLs**.
> * Include the `name` of the file and `url` containing the Base64 content.
> * Example using Python to encode a file:

```python
import base64

with open("static/sample.png", "rb") as f:
    encoded = base64.b64encode(f.read()).decode("utf-8")
attachment = {
    "name": "sample.png",
    "url": f"data:image/png;base64,{encoded}"
}
```

* Include attachments in the `attachments` array when sending tasks.
* **Round 1** creates a repo, pushes files, enables GitHub Pages, and notifies evaluation.
* **Round 2** updates repo, redeploys Pages, and sends updated evaluation.

---

## CSV Logs

* `submissions.csv` – Contains students’ email and secret.
* `tasks.csv` – Logs each task generated.
* `repos.csv` – Stores repo details submitted to `/evaluate`.
* `results.csv` – Stores evaluation results after Playwright & LLM checks.

---

## Utilities

* `utils/github_utils.py` – GitHub repository helper functions.
* `utils/templates.py` – Task templates for Round 1 & Round 2.
* `utils/database.py` – Handles CSV/SQLite logging.

---

## Notes

* Ensure **GitHub token** has `repo`, `workflow`, and `pages` permissions.
* Server must be reachable externally if instructors need to
