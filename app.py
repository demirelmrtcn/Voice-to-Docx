"""
Speak-to-DOCX Flask Application
Converts audio recordings to Word documents using OpenAI Whisper.
"""

import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename

from services.transcriber import transcribe_audio
from services.docx_generator import generate_docx

# Configuration
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100MB max upload
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
app.config["OUTPUT_FOLDER"] = os.path.join(os.path.dirname(__file__), "outputs")

# Ensure directories exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["OUTPUT_FOLDER"], exist_ok=True)

# Allowed audio extensions
ALLOWED_EXTENSIONS = {"mp3", "wav", "m4a", "ogg", "flac", "webm", "mp4", "mpeg", "mpga"}


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def cleanup_old_files(folder: str, max_age_hours: int = 24):
    """Remove files older than max_age_hours."""
    import time
    now = time.time()
    cutoff = now - (max_age_hours * 3600)
    
    for filename in os.listdir(folder):
        filepath = os.path.join(folder, filename)
        if os.path.isfile(filepath) and os.path.getmtime(filepath) < cutoff:
            try:
                os.remove(filepath)
            except Exception:
                pass


@app.route("/")
def index():
    """Render main upload page."""
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_file():
    """Handle file upload and transcription."""
    # Cleanup old files periodically
    cleanup_old_files(app.config["UPLOAD_FOLDER"])
    cleanup_old_files(app.config["OUTPUT_FOLDER"])
    
    # Check if file is present
    if "audio" not in request.files:
        return jsonify({"error": "Dosya bulunamadı"}), 400
    
    file = request.files["audio"]
    
    if file.filename == "":
        return jsonify({"error": "Dosya seçilmedi"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            "error": f"Desteklenmeyen dosya formatı. Desteklenen formatlar: {', '.join(ALLOWED_EXTENSIONS)}"
        }), 400
    
    try:
        # Generate unique filename
        original_filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())[:8]
        ext = original_filename.rsplit(".", 1)[1].lower()
        upload_filename = f"{unique_id}_{original_filename}"
        upload_path = os.path.join(app.config["UPLOAD_FOLDER"], upload_filename)
        
        # Save uploaded file
        file.save(upload_path)
        
        # Transcribe audio
        result = transcribe_audio(upload_path, model_name="large-v3")
        
        # Generate DOCX filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        docx_filename = f"transkripsiyon_{timestamp}_{unique_id}.docx"
        docx_path = os.path.join(app.config["OUTPUT_FOLDER"], docx_filename)
        
        # Generate Word document with timestamps
        generate_docx(
            transcription_result=result,
            output_path=docx_path,
            include_timestamps=True,
            source_filename=original_filename
        )
        
        # Cleanup uploaded file
        try:
            os.remove(upload_path)
        except Exception:
            pass
        
        return jsonify({
            "success": True,
            "message": "Transkripsiyon tamamlandı!",
            "language": result.get("language", "unknown"),
            "text_preview": result.get("text", "")[:500] + ("..." if len(result.get("text", "")) > 500 else ""),
            "segment_count": len(result.get("segments", [])),
            "download_url": f"/download/{docx_filename}",
            "filename": docx_filename
        })
        
    except Exception as e:
        # Cleanup on error
        if "upload_path" in locals() and os.path.exists(upload_path):
            try:
                os.remove(upload_path)
            except Exception:
                pass
        
        return jsonify({
            "error": f"İşlem sırasında hata oluştu: {str(e)}"
        }), 500


@app.route("/download/<filename>")
def download_file(filename: str):
    """Download generated DOCX file."""
    safe_filename = secure_filename(filename)
    file_path = os.path.join(app.config["OUTPUT_FOLDER"], safe_filename)
    
    if not os.path.exists(file_path):
        return jsonify({"error": "Dosya bulunamadı"}), 404
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=safe_filename,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


if __name__ == "__main__":
    print("=" * 50)
    print("  Speak-to-DOCX")
    print("  Ses Kaydından Word Dokümanı Oluşturucu")
    print("=" * 50)
    print("\n  Sunucu başlatılıyor...")
    print("  http://127.0.0.1:5000 adresinde çalışıyor\n")
    
    app.run(debug=True, host="127.0.0.1", port=5000)
