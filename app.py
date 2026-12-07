from io import BytesIO
from flask import Flask, request, send_file, jsonify
from PIL import Image
import qrcode

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "ok",
        "usage": "/qr?text=Hello+world&size=300"
    })


@app.route("/qr", methods=["GET"])
def generate_qr():
    text = (request.args.get("text") or request.args.get("data") or "").strip()
    if not text:
        return jsonify({"error": "Please provide 'text' parameter, e.g. /qr?text=Hello+world"}), 400

    try:
        target_size = int(request.args.get("size", 300))
        border = int(request.args.get("border", 2))
    except ValueError:
        return jsonify({"error": "'size' and 'border' must be numbers"}), 400

    if not (64 <= target_size <= 2000) or not (0 <= border <= 20):
        return jsonify({"error": "'size' must be 64-2000 and 'border' must be 0-20"}), 400

    fill_color = request.args.get("fill", "black")
    back_color = request.args.get("back", "white")

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=border,
    )
    qr.add_data(text)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")
    resized_img = qr_img.resize((target_size, target_size), Image.Resampling.LANCZOS)

    buf = BytesIO()
    resized_img.save(buf, format="PNG")
    buf.seek(0)

    return send_file(buf, mimetype="image/png")
