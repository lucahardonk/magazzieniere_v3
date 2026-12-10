# Magazziniere v3

A self-hosted inventory for my workshop: every component gets a storage address, and a web app with fuzzy search tells me where to find it.

![Type: Personal project](https://img.shields.io/badge/Type-Personal%20project-blue)
![Status: In use](https://img.shields.io/badge/Status-In%20use-brightgreen)
![Category: Dev Ops](https://img.shields.io/badge/Category-Dev%20Ops-purple)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

![Workshop Memory poster: shelves organised as cache, RAM and hard disk, with a local inventory database](project_poster.png)

## 📚 Contents

- [Project Description](#project-description)
- [How it works](#operation)
- [Technology and engineering decisions](#technology)
- [Project structure](#structure)
- [File guide](#files)
- [Installation and setup](#setup)
- [Project photos](#photos)
- [Authors and contributions](#authors)
- [Future work](#future)

<a id="project-description"></a>
## 🎯 Project Description

I built this mostly to **speed up my project work**. Doing many different projects, I collected lots of small components: most of them used rarely, but still worth keeping. At some point I had so many that I lost track of where each one was. Ordering a part again on Amazon was faster than searching for it, which is very expensive in the long run.

So I solved the problem **like a computer memory**, with three storage layers:

| Layer | In the workshop | What goes there |
| --- | --- | --- |
| **Hard disk** | Clearly labelled boxes, often nested inside other boxes | Rarely used items |
| **RAM** | The shelves | Near-daily stuff |
| **Cache** | The clip-hung bags (tweezers-style system) | Things I use more than once per project |

Remembering all those addresses (each box has its own name and address) is nearly impossible, so I made a **local database with a web GUI** that assigns each item to a location and finds it again with fuzzy search. Later I connected it through an **MCP server** to an AI chatbot, so I can simply ask where to retrieve an item.

The project is very useful and still in use. I fully recommend this approach to anyone who works with hardware professionally.

<a id="operation"></a>
## ⚙️ How It Works

1. **Search** (`/`): type a name (fuzzy match, top 5 results with a score of at least 60) or an ID (exact match). The item card shows its picture, quantity, **location** (e.g. `scaffale 3, box 12`) and description; the full inventory is listed below.
2. **Add** (`/add`): name, quantity, location, description and an optional picture. The ID is assigned automatically.
3. **Modify** (`/modify`) and **Remove** (`/remove`): by ID. An image is deleted only when no other item uses it.
4. **Export** (`/export`): downloads a `.zip` with `items.json` and all the item pictures, named with the date and time.
5. **Import** (`/import`): restores either an `items.json` or a full `.zip` export, after checking that the file is valid.

<a id="technology"></a>
## 🛠️ Technology and Engineering Decisions

| Technology or component | Role in this build | What I personally did |
| --- | --- | --- |
| Flask + Jinja2 templates | Web GUI and routes | Wrote the search, add, modify, remove, export and import pages |
| `rapidfuzz` | Fuzzy search by name | Tuned it to return the 5 best matches above a score cut-off of 60 |
| JSON file (`data/items.json`) | Inventory "database" | Stored id, name, quantity, location, description and image path |
| Werkzeug uploads | Item pictures in `static/images/` | Added safe upload handling and cleanup of unused images |
| Zip export / import | Backups | Bundled data and images in one file, with validation on import |
| Docker | Packaging | Wrote the `Dockerfile` and compose file; exported the image for the NAS |
| TrueNAS SCALE | Always-on home hosting | Deployed it as a custom app (`data/truenas-deploy.yaml`) |
| MCP server + AI chatbot | Ask "where is X?" in natural language | Connected the inventory to a chatbot (that integration isn't in this repository) |

### 🔍 Engineering Spotlight: Storage designed like a memory hierarchy

**Why I used it:** the real problem wasn't the software, it was the physical storage. Rarely used parts were taking the space of the frequently used ones, and nothing had a fixed address.

**Implementation:**
- Each layer has a different access cost, exactly like cache, RAM and disk: the bags on the wall are reachable without moving, the shelves are one step away, the nested boxes take time to open.
- Each box has a name and an address, and every item in the database points to one of them.
- Fuzzy search (`rapidfuzz.process.extract`) means I don't need to remember the exact name I gave a part: a partial or misspelled query is enough.

<a id="structure"></a>
## 🔧 Project Structure

```
Browser ──▶ Flask app (port 5000)
              ├── search  (rapidfuzz / ID) ─┐
              ├── add / modify / remove ────┼──▶ data/items.json
              ├── export (.zip) ◀───────────┤    static/images/
              └── import (.json / .zip) ────┘
AI chatbot ──▶ MCP server ──▶ inventory   (not in this repository)
```

<a id="files"></a>
## 📁 File Guide

| File or folder | Why open it? |
| --- | --- |
| [`app.py`](app.py) | Flask app: routes, fuzzy search, JSON load/save, image handling, zip export/import |
| [`data/items.json`](data/items.json) | The inventory (id, name, quantity, location, description, image) |
| [`templates/`](templates) | HTML pages for search, add, modify, remove, export and import |
| [`static/images/`](static/images) | Item pictures |
| [`backup_data/`](backup_data) | Example zip exports |
| [`data/truenas-deploy.yaml`](data/truenas-deploy.yaml) | Backup of the TrueNAS SCALE custom-app definition |
| [`Dockerfile`](Dockerfile), [`docker-compose.yaml`](docker-compose.yaml) | Container build and local run |
| [`requirements.txt`](requirements.txt) | Flask, rapidfuzz, Werkzeug and Flask's dependencies |
| `media/` | Photos and screenshot used in this README |
| `project_poster.png` | Project poster |

<a id="setup"></a>
## 🚀 Installation and Setup

**Requirements:** Python 3 or Docker.

1. **Prepare:**
   ```bash
   git clone https://github.com/lucahardonk/magazzieniere_v3.git
   cd magazzieniere_v3
   ```
2. **Configure:** to start with an empty inventory, replace `data/items.json` with `[]`.
3. **Run:** `docker compose up --build`, or `pip install -r requirements.txt && python3 app.py`.
4. **Verify:** open `http://localhost:5000` and search for an item name.

#### Deploying on a NAS (TrueNAS SCALE)

```bash
docker build -t magazzieniere_v3:latest .
docker save -o magazzieniere_v3.tar magazzieniere_v3:latest
scp magazzieniere_v3.tar <user>@<nas-ip>:<config-folder>/
sudo docker load -i <config-folder>/magazzieniere_v3.tar      # on the NAS
sudo docker run -d --name magazzieniere_v3 -p 5000:5000 magazzieniere_v3:latest
```

Map `data/` and `static/images/` to NAS folders so the inventory survives container updates, and use **Export** regularly as a backup.

<a id="photos"></a>
## 🖼️ Project Photos

![The workshop shelves with labelled boxes and rows of clip-hung component bags](media/shelves_overview.jpg)

*The whole system: labelled boxes ("hard disk") on the upper shelves, everyday items on the shelves ("RAM") and rows of clip-hung bags ("cache").*

![Close-up of the shelf side with the clip-hung bags](media/shelves_side.jpg)

*The cache layer up close: small parts I use repeatedly in a project, hung in bags so they can be grabbed without opening anything.*

![Magazziniere v3 web GUI: search box, item card with picture and location, and the full inventory list](media/webapp_search.png)

*The web GUI: the item card shows the picture, quantity and storage location; the complete inventory is listed below.*

<a id="authors"></a>
## 👤 Authors and Contributions

- **Luca Hardonk** designed the storage system, wrote the web app, deployed it on his NAS and connected it to an AI chatbot via MCP.

<a id="future"></a>
## 🔭 Future Work

- **What I'd add:** a REST API, so other tools (and the MCP server) can query the inventory without going through the HTML pages.
- **What I'd do differently:** the compose file runs with `FLASK_DEBUG=1` and mounts the source code, which is fine for development but not for the deployed copy; a separate production configuration would be safer.
