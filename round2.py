# round2.py
import csv
import uuid
import hashlib
import datetime
import json
import requests
from utils.templates import TASK_TEMPLATES  # Must have round2 field in templates
from utils.database import TASKS_CSV, REPOS_CSV, RESULTS_CSV  # Paths to CSV files

def already_sent_round2(email, task_id):
    """Check if Round 2 task was already sent"""
    try:
        with open(TASKS_CSV, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["email"] == email and row["task"] == task_id and row["round"] == "2":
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

def send_round2_tasks():
    """Send Round 2 tasks to repos listed in repos.csv"""
    try:
        with open(REPOS_CSV, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                email = row["email"]
                secret = row.get("secret", "")
                endpoint = row.get("endpoint", "")
                task_id_round1 = row["task"]

                if already_sent_round2(email, task_id_round1):
                    print(f"Round 2 already sent for {email}, skipping.")
                    continue

                # Pick corresponding template
                # For simplicity, match by template id prefix
                template_id = task_id_round1.split("-")[0]
                template = next((t for t in TASK_TEMPLATES if t["id"] == template_id), None)
                if not template or "round2" not in template:
                    print(f"No round2 template for {email}, task {task_id_round1}, skipping.")
                    continue

                # Pick first round2 variant (can randomize if needed)
                round2_variant = template["round2"][0]

                task_id = f"{task_id_round1}-r2"
                nonce = str(uuid.uuid4())

                seed = f"{email}-{datetime.datetime.utcnow().strftime('%Y-%m-%d-%H')}"

                brief = round2_variant["brief"].replace("${seed}", seed)
                attachments = []
                for att in round2_variant.get("attachments", []):
                    attachments.append({
                        "name": att["name"],
                        "url": att["url"].replace("${seed}", seed)
                    })

                checks = [c.replace("${seed}", seed) for c in round2_variant.get("checks", [])]

                task_payload = {
                    "email": email,
                    "task": task_id,
                    "round": 2,
                    "nonce": nonce,
                    "brief": brief,
                    "attachments": attachments,
                    "checks": checks,
                    "evaluation_url": round2_variant.get("evaluation_url", ""),  # TODO: set proper URL
                    "endpoint": endpoint,
                    "secret": secret
                }

                # Send POST request to student's endpoint
                try:
                    res = requests.post(endpoint, json=task_payload, timeout=10)
                    status_code = res.status_code
                    print(f"Sent Round 2 task to {email}, status: {status_code}")
                except Exception as e:
                    print(f"Failed to send Round 2 task to {email}: {e}")
                    status_code = "FAILED"

                task_payload["statuscode"] = status_code
                log_task(task_payload)

    except FileNotFoundError:
        print(f"{REPOS_CSV} not found. No repos to send Round 2 tasks.")

if __name__ == "__main__":
    send_round2_tasks()
