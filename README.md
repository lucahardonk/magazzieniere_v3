
📂 [Open project folder](file:///home/msi/Documents/Projects/magazzieniere_v3)

## 📦 Project Overview

Magazziniere v3 is a **Dockerized Flask web app** for managing inventory.

It uses a **JSON file** for persistent storage and supports:

- Adding, modifying, deleting items

- Fuzzy search by name (via `rapidfuzz`) or direct ID lookup

- Uploading and associating images with items

- Automatic cleanup of unused images
  

---
  

## 📖 Usage

1. **Start the app**
   ```bash
   python3 app.py
   ```
   or with Docker:
   ```bash
   docker compose up --build
   ```

2. **Access in browser**
   - [http://localhost:5000](http://localhost:5000)

3. **Features via UI**
   - Search items by ID or name (fuzzy)
   - Add new items
   - Modify existing ones
   - Remove items
   - Export inventory → JSON or Zip download
   - Import inventory → JSON or Zip upload

📷 Images are stored in `static/images/`.

---
  

### Exporting the image to NAS

If you want to deploy on another machine (e.g., NAS):

1. Build the updated image locally:

```bash

docker build -t magazzieniere_v3:latest .

```

2. Save the image to a tarball:

```bash

docker save -o magazzieniere_v3.tar magazzieniere_v3:latest

```

3. move the image on TrueNAS SCALE:

```bash

scp magazzieniere_v3.tar truenas_admin@192.168.1.171:/mnt/nvme_pool/configurations/magazzieniere_v3/

```

4. Load the image on TrueNAS SCALE:

```bash

sudo docker load -i /mnt/nvme_pool/configurations/magazzieniere_v3/magazzieniere_v3.tar

```

5. check you newly uploaded image:

```bash

sudo docker images

```


6. Run the new container:

```bash

sudo docker run -d --name magazzieniere_v3 -p 5000:5000 magazzieniere_v3:latest

```
Or if you’re using docker-compose.yaml with latest tag and the same name, restart the container

---

  

## 🧩 Code Overview

### Main components
- **`app.py`** → Flask application, routes, logic
- **`templates/`** → HTML templates (Jinja2, for UI pages)
- **`static/`** → CSS, JS, and uploaded images
- **`data/items.json`** → Database (JSON storage)

---

## ⚙️ Core Logic

1. **Home (`/`)**
   - Loads all items from `items.json`
   - Search:
     - 🔢 By **ID** → exact match
     - 🔤 By **name** → fuzzy search (via `rapidfuzz`)
   - Displays selected item details

2. **Add (`/add`)**
   - Generates a new incremental ID
   - Accepts: name, quantity, location, description, optional image
   - Saves to `items.json`

3. **Modify (`/modify`)**
   - Lookup by ID
   - If item exists:
     - Update fields
     - Replace image (old one deleted if unused)

4. **Remove (`/remove`)**
   - Delete item by ID
   - Deletes associated image if no other item references it

5. **Export (`/export`)**
   - One-click download of the current `items.json`  
   - File saved directly to browser’s **Downloads**

6. **Import (`/import`)**
   - Upload a new `items.json`
   - Validates filename (`items.json` only)
   - Overwrites existing inventory safely  
   - Prevents corrupt/invalid names JSON from breaking the app

---

## ✨ Features

- ✅ Add, edit, remove items  
- ✅ Search by ID or name (fuzzy match)  
- ✅ Image upload & cleanup  
- ✅ JSON file downloadable for backup   
- ✅ Safe Import JSON
- ✅ Fully Dockerized for Nas deployment

---

## 🔮 Future Improvements

- [ ] REST API endpoints for external integration  
- [ ] Integration with LLMs / MPC tools  

---

## 🧩 File & Folder Overview

### **`app.py`**
- Main Flask application
- Defines routes:
  - `/` (home, search items)
  - `/add`
  - `/modify`
  - `/remove`
  - `/export`
  - `/import`
- Contains utility functions for fuzzy search, JSON load/save, and image handling.

---

### **`data/items.json`**
- JSON “database” file
- Stores all inventory items:
  - `id`, `name`, `quantity`, `location`, `description`, `image_path`
- Updated whenever items are added, modified, removed, imported, or exported.

---

### **`docker-compose.yaml`**
- For **local development and testing**
- Defines how to run the app with Docker Compose
- Maps port `5000` → local machine
- Can mount volumes if needed (for persistence).

---

### **`Dockerfile`**
- Defines how to build the Docker image for the app
- Installs dependencies from `requirements.txt`
- Copies source code into container
- Runs Flask app on port `5000`.

---

### **`magazzieniere_v3.tar`**
- Exported Docker image (from `docker save`)
- Used to transfer the app to **TrueNAS SCALE**

---

### **`README.md`**
- Project documentation

---

### **`requirements.txt`**
- Python dependencies:
- Installed automatically inside the Docker image.

---

### **`static/images/`**
- Stores static files of the project (images)

---

### **`templates/`**
- HTML templates (Jinja2) for Flask routes and separation of styling

---

### **`truenas-deploy.yaml`**
- **Deployment manifest for TrueNAS SCALE**
- Similar to `docker-compose.yaml`, but tailored for SCALE’s App system
- just for backup, is a custom app definition of TrueNAS SCALE

---

## 🧠 Learnings so far

- Flask basics: routes, templates, forms  
- File upload handling with `Werkzeug`  
- Fuzzy search with `rapidfuzz`  
- JSON persistence without a database  
- Dockerizing Flask apps for portability  
- Running apps on a NAS environment  
