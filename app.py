
from flask import Flask, jsonify, request, render_template
import logging

import passguard
import passphrase_generator


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

# Avoid logging requests or submitted credentials.
app.logger.disabled = True
logging.getLogger("werkzeug").disabled = True


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "online",
        "application": "PassGuard",
        "version": "1.0"
    })


# ==========================================
# PASSWORD ANALYSIS API
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request."}), 400

    password = data.get("password")

    if not isinstance(password, str) or not password:
        return jsonify({"error": "Please enter a valid password."}), 400

    if len(password) > 1024:
        return jsonify({"error": "Password is too long."}), 400

    try:
        result = passguard.analyze_password_data(password)

        return jsonify(result)

    except Exception:
        # Never include the submitted password in error messages.
        return jsonify({
            "error": "Password analysis could not be completed."
        }), 500


# ==========================================
# PASSPHRASE GENERATOR API
# ==========================================

@app.route("/api/generate", methods=["POST"])
def generate():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request."}), 400

    word_count = data.get("word_count", 6)
    separator = data.get("separator", "-")

    try:
        generated = passphrase_generator.generate_passphrase(
            word_count=word_count,
            separator=separator
        )

        entropy = passphrase_generator.calculate_passphrase_entropy(
            word_count
        )

        result = passguard.analyze_password_data(
            generated,
            entropy_override=entropy
        )

        return jsonify({
            "passphrase": generated,
            "entropy": entropy,
            "analysis": result
        })

    except (ValueError, FileNotFoundError) as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:

        return jsonify({
            "error": "Passphrase generation could not be completed."
        }), 500


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
