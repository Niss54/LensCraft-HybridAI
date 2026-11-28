"""Deploy LensCraft (built Vue SPA + FastAPI + FFmpeg) to a free Hugging Face Docker Space.

Prerequisites:
1. Run `hf auth login` once (using a Hugging Face token with Write permission).
2. Ensure `backend/.env` and `frontend/.env` contain the required values.

Usage:
    python infra/hf_deploy.py
    python infra/hf_deploy.py --space lenscraft
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]

PUBLIC_VARS = (
    "VITE_FIREBASE_API_KEY",
    "VITE_FIREBASE_AUTH_DOMAIN",
    "VITE_FIREBASE_PROJECT_ID",
    "VITE_FIREBASE_STORAGE_BUCKET",
    "VITE_FIREBASE_MESSAGING_SENDER_ID",
    "VITE_FIREBASE_APP_ID",
    "VITE_RECAPTCHA_ENTERPRISE_SITE_KEY",
)

PUBLIC_BACKEND_VARS = (
    "GCP_PROJECT",
    "GOOGLE_CLIENT_ID",
    "VAPID_PUBLIC_KEY",
    "VAPID_SUBJECT",
    "ANDROID_APP_LINK_SHA256",
    "DRIVE_PICKER_API_KEY",
    "DRIVE_PICKER_APP_ID",
)

SECRET_BACKEND_VARS = (
    "GOOGLE_API_KEY",
    "GOOGLE_CLIENT_SECRET",
    "SESSION_SECRET",
    "TASKS_TOKEN",
    "VAPID_PRIVATE_KEY",
)


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip().strip('"').strip("'")
    return values


def space_host(namespace: str, space_name: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", f"{namespace}-{space_name}".lower()).strip("-")
    return f"https://{slug}.hf.space"


def build_space_readme(source_readme: Path) -> str:
    body = source_readme.read_text(encoding="utf-8") if source_readme.is_file() else "# LensCraft\n"
    if body.startswith("---\n"):
        return body
    frontmatter = (
        "---\n"
        "title: LensCraft\n"
        "emoji: 📸\n"
        "colorFrom: amber\n"
        "colorTo: gray\n"
        "sdk: docker\n"
        "app_port: 8080\n"
        "pinned: false\n"
        "license: mit\n"
        "---\n\n"
    )
    return frontmatter + body


def stage_workspace(dest: Path) -> None:
    """Copy deployable source tree without secrets, venvs, node_modules, or Android sources."""
    for name in ("Dockerfile", ".dockerignore", "LICENSE"):
        src = ROOT / name
        if src.is_file():
            shutil.copy2(src, dest / name)

    (dest / "README.md").write_text(build_space_readme(ROOT / "README.md"), encoding="utf-8")

    shutil.copytree(
        ROOT / "backend",
        dest / "backend",
        ignore=shutil.ignore_patterns(
            ".venv",
            ".blobs",
            "__pycache__",
            ".pytest_cache",
            ".ruff_cache",
            "*.pyc",
            "tests",
            ".env",
            "*.env",
        ),
    )
    shutil.copytree(
        ROOT / "frontend",
        dest / "frontend",
        ignore=shutil.ignore_patterns(
            "node_modules",
            "dist",
            ".vite",
            ".env",
            "*.env",
        ),
    )


def git_short_sha() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        )
        return out.strip()
    except Exception:
        return "local"


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy LensCraft to a Hugging Face Docker Space.")
    parser.add_argument("--space", default="lenscraft", help="Space name under your HF username.")
    parser.add_argument(
        "--model-flash",
        default="gemini-3-flash-preview",
        help="Backend Gemini Flash model id when using AI Studio key.",
    )
    parser.add_argument(
        "--wait",
        action="store_true",
        help="Poll Space runtime status until RUNNING or error.",
    )
    args = parser.parse_args()

    api = HfApi(token=os.environ.get("HF_TOKEN") or None)
    try:
        who = api.whoami()
    except Exception as exc:
        print(f"ERROR: Hugging Face login required ({exc}).")
        print(
            "Run: hf auth login (use a Write token from "
            "https://huggingface.co/settings/tokens)"
        )
        return 1

    username = who["name"]
    repo_id = f"{username}/{args.space}"
    url = space_host(username, args.space)

    backend_env = read_env(ROOT / "backend" / ".env")
    frontend_env = read_env(ROOT / "frontend" / ".env")
    if not backend_env.get("GOOGLE_API_KEY"):
        print("ERROR: GOOGLE_API_KEY is missing in backend/.env")
        return 1
    if not frontend_env.get("VITE_FIREBASE_API_KEY"):
        print("WARNING: frontend/.env is missing VITE_FIREBASE_API_KEY")

    print(f"Creating/ensuring Space {repo_id} (cpu-basic, docker) -> {url}")
    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        space_hardware="cpu-basic",
        private=False,
        exist_ok=True,
    )

    variables: dict[str, str] = {
        "USE_VERTEX_AI": "false",
        "CLOUD_STATE": "false",
        "BLOB_ROOT": "/app/.blobs",
        "MODEL_FLASH": args.model_flash,
        "HYBRID_CLIENT_MODEL": backend_env.get("HYBRID_CLIENT_MODEL", "gemini-3.8-flash"),
        "FRONTEND_ORIGIN": url,
        "OAUTH_REDIRECT_URI": f"{url}/auth/callback",
        "DRIVE_WEBHOOK_URL": f"{url}/drive/notify",
        "SESSION_SAME_SITE": "none",
        "SESSION_HTTPS_ONLY": "true",
        "ALLOW_DEV_LOGIN": "true",
    }
    for key in PUBLIC_BACKEND_VARS:
        if backend_env.get(key):
            variables[key] = backend_env[key]
    for key in PUBLIC_VARS:
        if frontend_env.get(key):
            variables[key] = frontend_env[key]

    print(f"Syncing {len(variables)} public Space variables...")
    for key, value in variables.items():
        api.add_space_variable(repo_id=repo_id, key=key, value=value)

    print("Syncing Space secrets...")
    for key in SECRET_BACKEND_VARS:
        value = backend_env.get(key, "")
        if value:
            api.add_space_secret(repo_id=repo_id, key=key, value=value)

    sha = git_short_sha()
    with tempfile.TemporaryDirectory(prefix="lenscraft-hf-") as tmp:
        stage = Path(tmp)
        stage_workspace(stage)
        print(f"Uploading staged Docker build context for {sha}...")
        api.upload_folder(
            repo_id=repo_id,
            repo_type="space",
            folder_path=str(stage),
            commit_message=f"Deploy LensCraft ({sha})",
        )

    print(f"Uploaded! Space page: https://huggingface.co/spaces/{repo_id}")
    print(f"Direct URL:          {url}")

    if args.wait:
        print("Waiting for Hugging Face Space build/startup (up to 10 min)...")
        deadline = time.time() + 600
        last_stage = ""
        while time.time() < deadline:
            runtime = api.get_space_runtime(repo_id=repo_id)
            stage_name = str(getattr(runtime, "stage", "UNKNOWN"))
            if stage_name != last_stage:
                print(f"  stage: {stage_name}")
                last_stage = stage_name
            if stage_name == "RUNNING":
                print(f"LIVE AND RUNNING: {url}")
                return 0
            if any(bad in stage_name for bad in ("ERROR", "FAILED")):
                print(f"Space build/runtime failed in stage {stage_name}")
                return 2
            time.sleep(10)
        print("Timed out waiting for Space RUNNING; check logs with: hf spaces logs " + repo_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
