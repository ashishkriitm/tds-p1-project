# round1.py
import csv
import uuid
import hashlib
import datetime
import json
import requests
from utils.templates import TASK_TEMPLATES  # Predefined task templates
from utils.database import TASKS_CSV  # Path to tasks.csv

SUBMISSIONS_CSV = "submissions.csv"  # Your student submissions
TASKS_CSV = "tasks.csv"               # Log of tasks sent

def generate_task_id(template_id, brief, attachments):
    """Generate a short task ID based on template + brief + attachments"""
    h = hashlib.sha1(json.dumps({"brief": brief, "attachments": attachments}).encode()).hexdigest()
    return f"{template_id}-{h[:5]}"

def get_seed(email):
    """Generate a deterministic seed based on email + hour"""
    now = datetime.datetime.utcnow()
    return f"{email}-{now.strftime('%Y-%m-%d-%H')}"

def already_sent(email, secret, round_num):
    """Check if this task was already sent"""
    try:
        with open(TASKS_CSV, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["email"] == email and row["secret"] == secret and row["round"] == str(round_num):
                    return True
    except FileNotFoundError:
        return False
    return False

def log_task(task_data):
    """Append task to tasks.csv"""
    fieldnames = ["timestamp","email","task","round","nonce","brief","attachments","checks","evaluation_url","endpoint","statuscode","secret"]
    row = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        **task_data
    }
    try:
        with open(TASKS_CSV, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if f.tell() == 0:
                writer.writeheader()
            writer.writerow(row)
    except Exception as e:
        print("Error logging task:", e)

def send_round1_tasks():
    """Main function to send Round 1 tasks to all submissions"""
    try:
        with open(SUBMISSIONS_CSV, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                email = row["email"]
                secret = row["secret"]
                endpoint = row["endpoint"]

                if already_sent(email, secret, 1):
                    print(f"Round 1 already sent for {email}, skipping.")
                    continue

                # Pick a random template (for simplicity, pick first)
                template = TASK_TEMPLATES[0]

                task_id = generate_task_id(template["id"], template["brief"], template.get("attachments", []))
                nonce = str(uuid.uuid4())

                seed = get_seed(email)

                # Parametrize brief and attachments
                brief = template["brief"].replace("${seed}", seed)
                attachments = []
                for att in template.get("attachments", []):
                    attachments.append({
                        "name": att["name"],
                        "url": att["url"].replace("${seed}", seed)
                    })

                checks = [c.replace("${seed}", seed) for c in template.get("checks", [])]

                task_payload = {
                    "email": email,
                    "task": task_id,
                    "round": 1,
                    "nonce": nonce,
                    "brief": brief,
                    "attachments": attachments,
                    "checks": checks,
                    "evaluation_url": template.get("evaluation_url", ""),  # TODO set proper URL
                    "endpoint": endpoint,
                    "secret": secret
                }

                # Send POST request to student's endpoint
                try:
                    res = requests.post(endpoint, json=task_payload, timeout=10)
                    status_code = res.status_code
                    print(f"Sent Round 1 task to {email}, status: {status_code}")
                except Exception as e:
                    print(f"Failed to send task to {email}: {e}")
                    status_code = "FAILED"

                task_payload["statuscode"] = status_code
                log_task(task_payload)

    except FileNotFoundError:
        print(f"{SUBMISSIONS_CSV} not found. Create it with student emails, secret, endpoint.")

if __name__ == "__main__":
    send_round1_tasks()
