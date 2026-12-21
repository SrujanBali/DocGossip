from flask import Blueprint, jsonify, request
from app.doc_services import upload_document

upload_doc_bp = Blueprint("doc_upload", __name__)

@upload_doc_bp.route("/<int:chat_id>", methods=["POST"])
def upload_document_route(chat_id):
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