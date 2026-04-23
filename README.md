# TextLens 🔍

AI-powered image text extractor using a local vision model (llama3.2-vision).  
Runs as a **local Flask web app** — drag-and-drop uploads OR pick from your `assets/samples/` gallery.

---

## Folder Structure

```
textlens/
├── app.py                  ← Flask server (run this)
├── templates/
│   └── index.html          ← Web UI (served by Flask)
├── assets/
│   └── samples/            ← Drop your images here — they appear in the gallery
├── .env.example            ← Copy to .env and add your credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1 — Clone

```bash
git clone https://github.com/your-username/textlens.git
cd textlens
```

### 2 — Virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### 4 — Configure credentials

```bash
cp .env.example .env
```

Edit `.env`:

```env
TEXTLENS_API_KEY=your_api_key_here
TEXTLENS_API_URL=https://chat.ivislabs.in
TEXTLENS_MODEL=llama3.2-vision:latest
```

---

## Running

```bash
# macOS / Linux
export $(grep -v '^#' .env | xargs) && python app.py

# Windows PowerShell
Get-Content .env | ForEach-Object {
  if ($_ -match '^([^#][^=]*)=(.*)$') {
    [System.Environment]::SetEnvironmentVariable($Matches[1].Trim(), $Matches[2].Trim())
  }
}
python app.py
```

Then open **http://localhost:5000** in your browser.

---

## Adding Images to the Gallery

Just drop any image into `assets/samples/`:

```
assets/
└── samples/
    ├── register_jan.jpg
    ├── attendance_sheet.png
    └── handwritten_form.jpg
```

Click the **Samples** tab in the UI — your images appear as a clickable gallery instantly (no restart needed).

Supported formats: `.jpg` `.jpeg` `.png` `.webp` `.bmp` `.gif`

---

## How It Works

```
Browser
  │
  ├─ Upload tab  → file picked in browser → base64 → POST /extract
  └─ Samples tab → click image → filename → POST /extract
                                                │
                                            Flask app.py
                                                │
                                         reads file from disk
                                         base64-encodes it
                                                │
                                      POST → llama3.2-vision API
                                                │
                                         extracted text
                                                │
                                         JSON response → UI
```

---

## API Routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Serves the web UI |
| `/samples` | GET | Lists filenames in `assets/samples/` |
| `/samples/<filename>` | GET | Serves a sample image |
| `/extract` | POST | Runs OCR extraction |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: flask` | Run `pip install -r requirements.txt` with venv active |
| `HTTP 401` | Wrong API key in `.env` |
| Gallery shows "No images" | Add images to `assets/samples/` |
| Port already in use | Change port: `python app.py` → edit `app.run(port=5001)` in `app.py` |
| CORS / fetch error | Make sure you're on `http://localhost:5000`, not opening the HTML directly |

---

## License

MIT
