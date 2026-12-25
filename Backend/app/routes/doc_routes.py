from flask import Blueprint, jsonify, request
from app.doc_services import upload_document, delete_document_chunks
from app import is_demo_user

upload_doc_bp = Blueprint("doc_upload", __name__)

@upload_doc_bp.route("/<int:chat_id>", methods=["POST"])
def upload_document_route(chat_id):
    user_email = (request.form.get("user_email") or "").strip().lower()
    demo_user = bool(user_email) and is_demo_user(user_email)

    llm_mode = (request.form.get("llm_mode") or "cloud")

    if llm_mode == "Cloud" or demo_user:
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

@upload_doc_bp.route("/<int:chat_id>", methods=["DELETE"])
def delete_document_chunks_route(chat_id):
    data = request.get_json()
    user_email = data.get("user_email")
    demo_user = is_demo_user(user_email)

    if demo_user:
        return jsonify({
                "success": False,
                "message": "Deleting PDF files from a demo account is not Permitted!"
            }), 403
    
    response = delete_document_chunks(chat_id)

    if response["success"]:
        return jsonify(response), 200
    else:
        return jsonify(response), 400