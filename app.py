from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

ALLOWED_DOMAINS = ["redgifs.com"]

@app.route("/download", methods=["POST"])
def download():
    data = request.get_json()
    url = data.get("url", "").strip()

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    if not any(d in url for d in ALLOWED_DOMAINS):
        return jsonify({"error": "Unsupported domain"}), 400

    try:
        result = subprocess.run(
            ["python", "-m", "yt_dlp", "-g", "--no-playlist", url],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            return jsonify({"error": result.stderr}), 500

        lines = result.stdout.strip().split("\n")
        if not lines or not lines[0]:
            return jsonify({"error": "No URL found"}), 500

        return jsonify({"success": True, "downloadUrl": lines[0]})

    except subprocess.TimeoutExpired:
        return jsonify({"error": "Timeout"}), 504
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
