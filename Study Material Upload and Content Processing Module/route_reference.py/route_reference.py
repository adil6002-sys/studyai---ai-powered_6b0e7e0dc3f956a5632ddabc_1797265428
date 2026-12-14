"""Feature route reference extracted from the supplied StudyAI backend/app.py.
These handlers are already registered in the integrated backend app.py in Module 5.
This file documents the module-specific server implementation; it is not a second Flask app.
"""

from flask import request, jsonify, g
import uuid
from app import app, require_auth
from app import save_data, get_all_data
from groq_service import generate_summary, generate_flashcards, generate_quiz, generate_study_schedule


def extract_text(file):

    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(file)

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif filename.endswith(".docx"):
        document = Document(file)

        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    elif filename.endswith(".txt"):
        return file.read().decode("utf-8", errors="ignore")

    raise ValueError(
        "Only PDF, DOCX and TXT files are supported."
    )


@app.route("/api/upload-material", methods=["POST"])
@require_auth
def upload_material():

    try:
        user_id = g.user_id

        subject = request.form.get("subject", "").strip()
        text = request.form.get("text", "").strip()

        uploaded_file = request.files.get("file")
        filename = "Pasted Text"

        if uploaded_file and uploaded_file.filename:

            filename = uploaded_file.filename

            if not filename.lower().endswith(
                (".pdf", ".docx", ".txt")
            ):
                return jsonify({
                    "error": "Unsupported file format."
                }), 400

            content = extract_text(uploaded_file)

        else:
            content = text

        if not subject:
            return jsonify({
                "error": "Subject is required."
            }), 400

        if len(content.strip()) < 10:
            return jsonify({
                "error": "Study material must contain at least 10 characters."
            }), 400

        material_id = str(uuid.uuid4())

        material = {
            "user_id": user_id,
            "subject": subject,
            "filename": filename,
            "content": content,
            "word_count": len(content.split()),
            "preview": content[:500]
        }

        save_data("materials", material, material_id)

        return jsonify({
            "status": "success",
            "message": "Material uploaded successfully.",
            "material_id": material_id,
            "filename": filename,
            "word_count": len(content.split()),
            "preview": content[:500]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
