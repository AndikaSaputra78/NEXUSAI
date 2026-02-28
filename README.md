# ⚡ AI Website Builder

Generate beautiful websites from text prompts — no external AI API needed.

## 🚀 Quick Start

### 1. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Run the server
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

---

## 📁 Structure

```
ai-builder/
├── backend/
│   ├── app.py           # Flask server + AI generator
│   ├── requirements.txt
│   └── database.db      # Auto-created on first run
├── frontend/
│   └── index.html       # Single-file frontend
└── README.md
```

---

## 🔑 Features

- ✅ **Register & Login** — User authentication with hashed passwords
- ✅ **API Key System** — Each user gets a unique `sk-` prefixed API key
- ✅ **POST /api/generate** — Secured endpoint with `x-api-key` header validation
- ✅ **Local AI Generator** — No OpenAI/external API required
- ✅ **Live Preview** — Preview generated website inside an iframe
- ✅ **Download HTML** — Export generated website as `.html` file
- ✅ **5 Website Types** — Landing, Portfolio, Store, Blog, Restaurant
- ✅ **Color Themes** — dark, blue, green, red, purple

---

## 🌐 API Usage

### Register
```http
POST /api/register
Content-Type: application/json

{ "username": "john", "password": "secret" }
```

### Login
```http
POST /api/login
Content-Type: application/json

{ "username": "john", "password": "secret" }
```

### Generate Website
```http
POST /api/generate
Content-Type: application/json
x-api-key: sk-your-api-key-here

{ "prompt": "Dark landing page for a tech startup" }
```

---

## 💡 Example Prompts

- `Dark landing page for a tech startup with purple theme`
- `Green portfolio website for a web developer`  
- `Blue online store for electronics`
- `Red restaurant website with menu`
- `Purple blog for tech articles`
