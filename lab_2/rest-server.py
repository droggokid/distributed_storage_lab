from flask import Flask, make_response, g, request, send_file
import sqlite3, base64
from lab_1.write_file import write_file
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect("lab_2/files.db", detect_types=sqlite3.PARSE_DECLTYPES)

        g.db.row_factory = sqlite3.Row

        return g.db


def close_db(e=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


app = Flask(__name__)

app.teardown_appcontext(close_db)


@app.route("/")
def hello():
    return make_response({"message": "Hello, World!"})


@app.route("/files", methods=["POST"])
def add_files():
    payload = request.get_json()
    file_name = payload.get("file_name")
    content_type = payload.get("content-type")
    file_data = base64.b64decode(payload.get("contents_b64"))
    size = len(file_data)

    blob_name = write_file(file_data)

    db = get_db()

    cursor = db.execute(
        "INSERT INTO 'file' ('filename', 'size', 'content_type', 'blob_name') VALUES (?, ?, ?, ?)",
        (file_name, size, content_type, blob_name),
    )

    db.commit()

    return make_response(
        {"id": cursor.lastrowid, "message": "File added successfully."}, 201
    )


@app.route("/files", methods=["GET"])
def list_files():
    db = get_db()
    cursor = db.execute("SELECT * FROM 'file'")
    if not cursor:
        return make_response({"message": "Error communicating with database."}, 500)
    files = cursor.fetchall()
    files = [dict(f) for f in files]
    return make_response({"files": files})


@app.route("/files/<int:file_id>", methods=["GET", "HEAD"])
def get_file(file_id):
    db = get_db()

    f = db.execute(
        "SELECT * FROM 'file' WHERE id=?",
        (file_id,),
    ).fetchone()

    if f is None:
        return make_response({"message": "File not found."}, 404)

    f = dict(f)
    file_path = PROJECT_ROOT / f["blob_name"]

    # HEAD only returns metadata/headers, not the file body
    if request.method == "HEAD":
        response = make_response("", 200)
        response.headers["Content-Type"] = f["content_type"]
        response.headers["Content-Length"] = f["size"]
        response.headers["X-Filename"] = f["filename"]
        return response

    return send_file(
        file_path,
        mimetype=f["content_type"],
    )


@app.route("/files/<int:file_id>", methods=["DELETE"])
def delete_file(file_id):
    db = get_db()

    f = db.execute(
        "SELECT * FROM 'file' WHERE id=?",
        (file_id,),
    ).fetchone()

    if f is None:
        return make_response({"message": "File not found."}, 404)

    f = dict(f)

    file_path = PROJECT_ROOT / f["blob_name"]

    # Delete blob from filesystem
    file_path.unlink(missing_ok=True)

    # Delete metadata from database
    db.execute("DELETE FROM 'file' WHERE id=?", [file_id])
    db.commit()

    return make_response("", 204)


app.run(host="localhost", port=9000)
