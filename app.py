
import sys
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Flask, render_template, request, jsonify


PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "checker"))

from checker import check_constitution
from document_reader import extract_text


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_TEXT_LENGTH = 100_000


def show_error(message, status_code=400):
    return render_template(
        "index.html",
        error=message
    ), status_code


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        uploaded_file = request.files.get("constitution")
        sponsorship = request.form.get("asuc_sponsored")

        if not uploaded_file or not uploaded_file.filename:
            return show_error(
                "Please upload a constitution."
            )

        extension = Path(
            uploaded_file.filename
        ).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            return show_error(
                "Unsupported file type. "
                "Please use PDF, DOCX, or TXT."
            )

        if sponsorship not in ["yes", "no"]:
            return show_error(
                "Please select a sponsorship status."
            )

        asuc_sponsored = sponsorship == "yes"

        try:
            with TemporaryDirectory() as temp_directory:
                file_path = (
                    Path(temp_directory)
                    / ("constitution" + extension)
                )

                uploaded_file.save(file_path)

                if file_path.stat().st_size == 0:
                    return show_error(
                        "The uploaded file is empty."
                    )

                constitution = extract_text(file_path)

                if len(constitution) > MAX_TEXT_LENGTH:
                    return show_error(
                        "The document is too long to process. "
                        "Please upload a shorter constitution."
                    )

                report = check_constitution(
                    constitution,
                    asuc_sponsored
                )

            return render_template(
                "results.html",
                report=report,
                filename=uploaded_file.filename,
                asuc_sponsored=asuc_sponsored
            )

        except (FileNotFoundError, ValueError) as error:
            return show_error(str(error))

        except Exception:
            app.logger.exception(
                "Constitution processing failed."
            )

            return show_error(
                "An unexpected error occurred while "
                "processing your constitution. "
                "Please try again.",
                500
            )

    return render_template("index.html")


@app.errorhandler(413)
def file_too_large(error):
    return show_error(
        "Upload is too large. "
        "The maximum request size is 10 MB.",
        413
    )


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "object-src 'none'; "
        "frame-ancestors 'none'; "
        "form-action 'self'; "
        "base-uri 'self'"
    )

    return response


if __name__ == "__main__":
    app.run(
        debug=os.environ.get("FLASK_DEBUG") == "1"
    )