import os
import base64
import requests
from fastapi import FastAPI, Request

# ---------------------------
# Environment configuration
# ---------------------------
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
SECRET_KEY = os.getenv("SECRET")
USERNAME = "ashishkriitm"  # your GitHub username

app = FastAPI()

# ---------------------------
# Utility functions
# ---------------------------
def validate_secret(secret: str) -> bool:
    """Validate the secret key."""
    return secret == SECRET_KEY

def create_github_repo(repo_name: str):
    """Create a new public GitHub repository."""
    if not GITHUB_TOKEN:
        print("GITHUB_TOKEN not set.")
        return None

    payload = {
        'name': repo_name,
        'private': False,
        'auto_init': True,
        'license_template': 'mit'
    }
    headers = {'Authorization': f'token {GITHUB_TOKEN}', 'Accept': 'application/vnd.github.v3+json'}
    response = requests.post('https://api.github.com/user/repos', json=payload, headers=headers)

    if response.status_code != 201:
        print(f"Failed to create repo: {response.content}")
        return None
    return response.json()

def push_files_to_repo(repo_name: str, files: list[dict]):
    """Push files to GitHub repository."""
    headers = {'Authorization': f'token {GITHUB_TOKEN}', 'Accept': 'application/vnd.github.v3+json'}

    for file in files:
        file_name = file["name"]
        content = file["content"]
        content_b64 = base64.b64encode(content.encode('utf-8')).decode('utf-8')

        payload = {"message": f"Add {file_name}", "content": content_b64}
        url = f'https://api.github.com/repos/{USERNAME}/{repo_name}/contents/{file_name}'

        resp = requests.put(url, headers=headers, json=payload)
        if resp.status_code not in [200, 201]:
            print(f"Failed to create/update {file_name}: {resp.status_code} {resp.content}")

def enable_github_pages(repo_name: str):
    """Enable GitHub Pages."""
    headers = {'Authorization': f'token {GITHUB_TOKEN}', 'Accept': 'application/vnd.github+json'}
    payload = {'source': {'branch': 'main', 'path': '/'}}

    resp = requests.post(f'https://api.github.com/repos/{USERNAME}/{repo_name}/pages', json=payload, headers=headers)
    if resp.status_code not in [201, 202, 409]:
        print(f"Failed to enable Pages: {resp.content}")
    else:
        print(f"GitHub Pages enabled for '{repo_name}'.")

# ---------------------------
# Round handlers
# ---------------------------
def round1(data):
    """Handle Round 1: create repo, push files, enable Pages, notify."""
    repo_name = f"{data['task']}_{data['nonce']}"
    files = [
        {"name": "index.html", "content": f"<h1>{data['task']}</h1><p>{data['brief']}</p>"},
        {"name": "README.md", "content": f"# {data['task']}\n\n{data['brief']}"},
        {"name": "LICENSE", "content": "MIT License"}
    ]

    repo_info = create_github_repo(repo_name)
    if repo_info:
        push_files_to_repo(repo_name, files)
        enable_github_pages(repo_name)

        if "evaluation_url" in data:
            payload = {
                "email": data["email"],
                "task": data["task"],
                "round": data["round"],
                "nonce": data["nonce"],
                "repo_url": repo_info["html_url"],
                "commit_sha": "N/A",
                "pages_url": f"https://{USERNAME}.github.io/{repo_name}/"
            }
            try:
                requests.post(data["evaluation_url"], json=payload, timeout=10)
            except Exception as e:
                print("Evaluation notify failed:", e)
    return repo_info

def round2(data):
    """Handle Round 2: update repo, redeploy Pages, notify."""
    repo_name = f"{data['task']}_{data['nonce']}"
    files = [
        {"name": "index.html", "content": f"<h1>{data['task']} - Updated Round 2</h1><p>{data['brief']}</p>"},
        {"name": "README.md", "content": f"# {data['task']} - Round 2\n\n{data['brief']}"}
    ]
    push_files_to_repo(repo_name, files)
    enable_github_pages(repo_name)

    payload = {
        "email": data["email"],
        "task": data["task"],
        "round": data["round"],
        "nonce": data["nonce"],
        "repo_url": f"https://github.com/{USERNAME}/{repo_name}",
        "commit_sha": "N/A",
        "pages_url": f"https://{USERNAME}.github.io/{repo_name}/"
    }
    try:
        requests.post(data["evaluation_url"], json=payload, timeout=10)
    except Exception as e:
        print("Round 2 notify failed:", e)

    return {"repo": payload["repo_url"], "pages": payload["pages_url"]}

# ---------------------------
# API routes
# ---------------------------
@app.get("/")
def root():
    return {"message": "Server running"}

@app.post("/handle_task")
async def handle_task(request: Request):
    data = await request.json()
    print("Received task:", data)

    if not validate_secret(data.get("secret", "")):
        return {"error": "Invalid secret"}

    if data.get("round") == 1:
        repo_info = round1(data)
    elif data.get("round") == 2:
        repo_info = round2(data)
    else:
        return {"error": "Invalid round"}

    return {"message": "Task processed", "repo_info": repo_info}

# ---------------------------
# Main entry
# ---------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
