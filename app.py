from flask import Flask, request, render_template, redirect, url_for, send_file
from rapidfuzz import process
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime
import zipfile
import io



# Constants
UPLOAD_FOLDER = 'static/images'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
JSON_PATH = 'data/items.json'

# Flask app config
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Utility: fuzzy search
def fuzzy_search(query, choices):
    matches = process.extract(query, choices, limit=5, score_cutoff=60)
    return [match[0] for match in matches]


# Utility: allowed image file
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Utility: load/save JSON
def load_items():
    if not os.path.exists(JSON_PATH):
        return []
    with open(JSON_PATH, 'r') as f:
        return json.load(f)

def save_items(items):
    with open(JSON_PATH, 'w') as f:
        json.dump(items, f, indent=4)

# Home page: search and display
@app.route("/", methods=["GET", "POST"])
@app.route("/", methods=["GET", "POST"])
def index():
    items = load_items()
    items.sort(key=lambda x: x["id"])  # Sort by ID

    query = request.form.get("query", "")
    match_index = int(request.form.get("match_index", 0))
    matches = []
    selected = None

    if query:
        if query.isdigit():
            # 🔢 Search by ID
            query_id = int(query)
            selected = next((item for item in items if item["id"] == query_id), None)
        else:
            # 🔤 Try exact match first (case-insensitive)
            query_lower = query.lower()
            matched_items = []
            
            # First try exact full match
            matched_items = [item for item in items if item["name"].lower() == query_lower]
            
            # If no exact match, try exact word match
            if not matched_items:
                import re
                # Create a regex pattern to match the query as a whole word
                pattern = r'\b' + re.escape(query_lower) + r'\b'
                matched_items = [item for item in items if re.search(pattern, item["name"].lower())]
            
            # If still no match, use fuzzy search
            if not matched_items:
                name_map = {item["name"].lower(): item["name"] for item in items}
                fuzzy_matches = fuzzy_search(query_lower, list(name_map.keys()))
                
                if fuzzy_matches:
                    matches = fuzzy_matches
                    # Get all items that match the fuzzy results
                    matched_items = [item for item in items if item["name"].lower() in [m.lower() for m in fuzzy_matches]]
            
            # Select the item based on match_index
            if matched_items:
                # Build matches list for display
                matches = [item["name"] for item in matched_items]
                # Clamp index to valid range
                match_index = max(0, min(match_index, len(matched_items) - 1))
                selected = matched_items[match_index]
    else:
        if items:
            selected = items[0]
    return render_template(
        "index.html",
        item=selected,
        query=query,
        matches=matches,
        match_index=match_index,
        all_items=items
    )



@app.route("/add", methods=["GET", "POST"])
def add_item():
    if request.method == "POST":
        items = load_items()

        # Find lowest available ID
        existing_ids = sorted(item["id"] for item in items)
        new_id = 1
        for i in existing_ids:
            if new_id < i:
                break
            new_id += 1

        # Get form data
        name = request.form["name"]
        quantity = int(request.form["quantity"])
        location = request.form["location"]
        description = request.form["description"]
        file = request.files.get("image")
        image_path = ""

        # Only save image if provided and valid
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image_path = filename

        # Create new item
        new_item = {
            "id": new_id,
            "name": name,
            "quantity": quantity,
            "location": location,
            "description": description,
            "image_path": image_path
        }

        items.append(new_item)
        save_items(items)
        return redirect(url_for("index"))

    return render_template("add_item.html")


@app.route("/remove", methods=["GET", "POST"])
def remove_item():
    message = ""

    if request.method == "POST":
        try:
            item_id = int(request.form["item_id"])
            items = load_items()
            item_to_remove = next((item for item in items if item["id"] == item_id), None)

            if item_to_remove:
                image_path = item_to_remove["image_path"]

                # Remove the item from the list
                new_items = [item for item in items if item["id"] != item_id]

                # Check if any other item uses the same image
                image_still_used = any(item["image_path"] == image_path for item in new_items)

                # If not used, delete the image file (if it exists)
                if image_path and not image_still_used:
                    full_path = os.path.join(app.config['UPLOAD_FOLDER'], image_path)
                    try:
                        if os.path.exists(full_path):
                            os.remove(full_path)
                    except Exception as e:
                        print(f"⚠️ Failed to remove image: {e}")

                save_items(new_items)
                message = f"✅ Item with ID {item_id} removed."
            else:
                message = f"⚠️ No item found with ID {item_id}."
        except Exception as e:
            message = f"❌ Error: {e}"

    return render_template("remove_item.html", message=message)



@app.route("/modify", methods=["GET", "POST"])
def modify_item():
    items = load_items()
    item = None
    message = ""

    if request.method == "POST":
        if "lookup_id" in request.form:
            try:
                lookup_id = int(request.form["lookup_id"])
                item = next((i for i in items if i["id"] == lookup_id), None)
                if not item:
                    message = f"⚠️ Item with ID {lookup_id} not found."
            except:
                message = "❌ Invalid ID."
        elif "id" in request.form:  # Update form submission
            item_id = int(request.form["id"])
            file = request.files.get("image")

            for i in range(len(items)):
                if items[i]["id"] == item_id:
                    image_path = items[i]["image_path"]

                    # If a new image was uploaded, replace the image
                    if file and allowed_file(file.filename):
                        # Delete old image (optional)
                        try:
                            old_path = os.path.join(app.config['UPLOAD_FOLDER'], image_path)
                            if os.path.exists(old_path):
                                os.remove(old_path)
                        except Exception as e:
                            print(f"Warning: could not delete old image: {e}")

                        # Save new image
                        filename = secure_filename(file.filename)
                        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                        image_path = filename

                    items[i] = {
                        "id": item_id,
                        "name": request.form["name"],
                        "quantity": int(request.form["quantity"]),
                        "location": request.form["location"],
                        "description": request.form["description"],
                        "image_path": image_path
                    }
                    save_items(items)
                    message = f"✅ Item {item_id} updated."
                    break
            else:
                message = f"❌ Item {item_id} not found."

    return render_template("modify_item.html", item=item, message=message)

@app.route("/export")
def export_items():
    # Define paths
    json_path = JSON_PATH
    image_folder = app.config['UPLOAD_FOLDER']

    # Create an in-memory ZIP
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add items.json to the root of the ZIP
        if os.path.exists(json_path):
            zipf.write(json_path, arcname='items.json')

        # Add all image files in static/images/
        if os.path.exists(image_folder):
            for filename in os.listdir(image_folder):
                filepath = os.path.join(image_folder, filename)
                if os.path.isfile(filepath):
                    zipf.write(filepath, arcname=f'images/{filename}')

    # Prepare for sending
    zip_buffer.seek(0)
    export_name = f"export_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.zip"

    # Send file as a download
    return send_file(
        zip_buffer,
        as_attachment=True,
        download_name=export_name,
        mimetype='application/zip'
    )

@app.route("/import", methods=["GET", "POST"])
def import_items():
    message = ""
    if request.method == "POST":
        file = request.files.get("file")

        if not file or not file.filename:
            message = "⚠️ No file selected."
        elif file.filename.endswith(".zip"):
            # --- Handle ZIP import ---
            import zipfile
            import io

            try:
                zip_data = io.BytesIO(file.read())

                with zipfile.ZipFile(zip_data, "r") as zip_ref:
                    # Extract items.json
                    if "items.json" not in zip_ref.namelist():
                        return render_template("import.html", message="❌ ZIP missing items.json")

                    # Read and validate JSON
                    with zip_ref.open("items.json") as json_file:
                        data = json.load(json_file)
                        if not isinstance(data, list):
                            return render_template("import.html", message="❌ Invalid JSON structure (must be a list).")

                    # ✅ Save JSON
                    os.makedirs(os.path.dirname(JSON_PATH), exist_ok=True)
                    with open(JSON_PATH, "w") as f:
                        json.dump(data, f, indent=4)

                    # ✅ Extract images
                    image_folder = app.config["UPLOAD_FOLDER"]
                    os.makedirs(image_folder, exist_ok=True)

                    for name in zip_ref.namelist():
                        if name.startswith("images/") and not name.endswith("/"):
                            filename = os.path.basename(name)
                            target_path = os.path.join(image_folder, filename)

                            # Overwrite existing images
                            with zip_ref.open(name) as source, open(target_path, "wb") as target:
                                target.write(source.read())

                message = "✅ ZIP imported successfully! All data and images replaced."
            except Exception as e:
                message = f"❌ Failed to import ZIP: {e}"

        elif file.filename == "items.json":
            # --- Handle JSON-only import (legacy) ---
            try:
                data = json.load(file)
                if not isinstance(data, list):
                    message = "❌ Invalid JSON file (must be a list)."
                else:
                    with open(JSON_PATH, "w") as f:
                        json.dump(data, f, indent=4)
                    return redirect(url_for("index"))
            except Exception as e:
                message = f"❌ Failed to import JSON: {e}"
        else:
            message = "⚠️ File must be either 'items.json' or a .zip export."

    return render_template("import.html", message=message)



# Start app
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
