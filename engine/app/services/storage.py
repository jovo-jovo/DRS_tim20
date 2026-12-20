import os
import uuid

from flask import current_app

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "gif"}


class ImageError(ValueError):
    """Neispravna slika; poruka je spremna za {"error": ...} odgovor sa statusom 400."""


def save_image(file):
    """Čuva sliku iz request.files i vraća njen URL, npr. "/uploads/3f2a....jpg".

    URL je relativan: klijent ispred dodaje adresu engine-a (VITE_API_URL).
    Za deployment se mijenja samo ova funkcija (npr. upload na Cloudinary).

    Upotreba u ruti:
        try:
            url = save_image(request.files.get("image"))
        except ImageError as e:
            return jsonify({"error": str(e)}), 400
    """
    if file is None or file.filename == "":
        raise ImageError("Slika nije poslata")

    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if extension not in ALLOWED_EXTENSIONS or not file.mimetype.startswith("image/"):
        raise ImageError("Dozvoljeni formati slike: jpg, jpeg, png, webp, gif")

    # Novo nasumično ime: nema sudara imena ni opasnih putanja iz originalnog imena
    filename = f"{uuid.uuid4().hex}.{extension}"
    folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    file.save(os.path.join(folder, filename))

    return f"/uploads/{filename}"
