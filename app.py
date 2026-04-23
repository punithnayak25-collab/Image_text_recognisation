"""
TextLens — Flask server
Serves the UI and proxies requests to the vision model API.
"""

import base64
import os
import requests
from flask import Flask, render_template, request, jsonify, send_from_directory

# ── Configuration ─────────────────────────────────────────────────────────────
API_KEY      = os.environ.get("TEXTLENS_API_KEY", "")
API_BASE_URL = os.environ.get("TEXTLENS_API_URL", "https://chat.ivislabs.in")
MODEL_NAME   = os.environ.get("TEXTLENS_MODEL",   "llama3.2-vision:latest")

# Always resolve SAMPLES_DIR relative to this file, then make it absolute
BASE_DIR    = os.path.abspath(os.path.dirname(__file__))
SAMPLES_DIR = os.path.join(BASE_DIR, "assets", "samples")
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}

app = Flask(__name__)

# ── Helpers ───────────────────────────────────────────────────────────────────

def encode_image_bytes(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def build_endpoint(api_url: str) -> str:
    url = api_url.strip().rstrip("/")
    if url.endswith("/api/chat/completions"):
        return url
    if url.endswith("/api"):
        return url + "/chat/completions"
    return url + "/api/chat/completions"


def call_vision_api(image_b64: str, prompt: str,
                    api_url: str, api_key: str, model: str) -> str:
    endpoint = build_endpoint(api_url)
    headers  = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt, "images": [image_b64]}]
    }
    resp = requests.post(endpoint, headers=headers, json=payload, timeout=120)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html",
                           default_url=API_BASE_URL,
                           default_model=MODEL_NAME,
                           default_key=API_KEY)


@app.route("/samples")
def list_samples():
    """Return list of image filenames in assets/samples/."""
    print(f"[DEBUG] SAMPLES_DIR = {SAMPLES_DIR}")
    print(f"[DEBUG] exists      = {os.path.isdir(SAMPLES_DIR)}")

    if not os.path.isdir(SAMPLES_DIR):
        os.makedirs(SAMPLES_DIR, exist_ok=True)
        return jsonify([])

    all_files = os.listdir(SAMPLES_DIR)
    print(f"[DEBUG] all files   = {all_files}")

    files = [
        f for f in sorted(all_files)
        if os.path.splitext(f)[1].lower() in ALLOWED_EXT
    ]
    print(f"[DEBUG] image files = {files}")
    return jsonify(files)


@app.route("/samples/<path:filename>")
def serve_sample(filename):
    """Serve a sample image."""
    safe = os.path.basename(filename)          # prevent path traversal
    full = os.path.join(SAMPLES_DIR, safe)
    print(f"[DEBUG] serving sample: {full}")
    return send_from_directory(SAMPLES_DIR, safe)


@app.route("/extract", methods=["POST"])
def extract():
    data     = request.get_json(force=True)
    prompt   = data.get("prompt", "").strip()
    api_url  = data.get("api_url",  API_BASE_URL).strip()
    api_key  = data.get("api_key",  API_KEY).strip()
    model    = data.get("model",    MODEL_NAME).strip()
    sample   = data.get("sample")
    b64_data = data.get("image_b64")

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    if sample:
        path = os.path.join(SAMPLES_DIR, os.path.basename(sample))
        print(f"[DEBUG] loading sample: {path}, exists={os.path.exists(path)}")
        if not os.path.exists(path):
            return jsonify({"error": f"Sample not found: {sample} (looked in {SAMPLES_DIR})"}), 404
        with open(path, "rb") as f:
            image_b64 = encode_image_bytes(f.read())
    elif b64_data:
        image_b64 = b64_data
    else:
        return jsonify({"error": "No image provided"}), 400

    endpoint = build_endpoint(api_url)

    try:
        result = call_vision_api(image_b64, prompt, api_url, api_key, model)
        return jsonify({"result": result, "endpoint": endpoint})
    except requests.HTTPError as e:
        return jsonify({"error": f"API error {e.response.status_code}: {e.response.text}",
                        "endpoint": endpoint}), 502
    except Exception as e:
        return jsonify({"error": str(e), "endpoint": endpoint}), 500


if __name__ == "__main__":
    print(f"[TextLens] BASE_DIR    = {BASE_DIR}")
    print(f"[TextLens] SAMPLES_DIR = {SAMPLES_DIR}")
    print(f"[TextLens] Samples exist: {os.path.isdir(SAMPLES_DIR)}")
    app.run(debug=True, port=5000)