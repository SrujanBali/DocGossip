from flask import Blueprint, jsonify, request
from app.doc_services import upload_document
from app import is_demo_user

upload_doc_bp = Blueprint("doc_upload", __name__)

@upload_doc_bp.route("/<int:chat_id>", methods=["POST"])
def upload_document_route(chat_id):
    llm_mode = (request.form.get("llm_mode") or "Cloud")

    if llm_mode == "Cloud":
        return jsonify({
            "success": False,
            "message": "Uploads are disabled for the live cloud demo. Use the pre-loaded sample PDF or run DocGossip locally to upload your own."
        }), 403
    file = request.files.get("file")
    file_name = (
        request.form.get("file_name")
        or (file.filename if file else "")
    ).strip()
    
    response = upload_document(file, chat_id, file_name)

    if response["success"]:
        return jsonify(response), 201
    else:
        return jsonify(response), 400