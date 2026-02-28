from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3, hashlib, secrets, os, re

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)
DB = 'database.db'

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            api_key TEXT UNIQUE NOT NULL
        )''')
        db.commit()

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/api/firebase-login', methods=['POST'])
def firebase_login():
    """Accept Firebase Google login — create user if not exists, return API key."""
    data = request.json
    email = data.get('email', '').strip()
    name = data.get('name', email)
    # id_token from Firebase could be verified with firebase-admin, but for
    # local/simple use we trust it if email is present (add firebase-admin for production)
    if not email:
        return jsonify({'error': 'Email required'}), 400
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE username=?', (email,)).fetchone()
        if user:
            return jsonify({'api_key': user['api_key'], 'username': user['username']})
        # New user — auto-create
        api_key = 'sk-' + secrets.token_hex(24)
        db.execute('INSERT INTO users (username, password, api_key) VALUES (?,?,?)',
                   (email, hash_password(secrets.token_hex(16)), api_key))
        db.commit()
    return jsonify({'api_key': api_key, 'username': name})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username','').strip()
    password = data.get('password','').strip()
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    api_key = 'sk-' + secrets.token_hex(24)
    try:
        with get_db() as db:
            db.execute('INSERT INTO users (username, password, api_key) VALUES (?,?,?)',
                       (username, hash_password(password), api_key))
            db.commit()
        return jsonify({'message': 'Registered successfully', 'api_key': api_key})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username already exists'}), 409

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username','')
    password = data.get('password','')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE username=? AND password=?',
                          (username, hash_password(password))).fetchone()
    if user:
        return jsonify({'message': 'Login successful', 'api_key': user['api_key'], 'username': user['username']})
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/generate', methods=['POST'])
def generate():
    api_key = request.headers.get('x-api-key','')
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE api_key=?', (api_key,)).fetchone()
    if not user:
        return jsonify({'error': 'Invalid API key'}), 401

    data = request.json
    prompt = data.get('prompt','').strip()
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400

    html = generate_html(prompt)
    return jsonify({'html': html})

def generate_html(prompt):
    p = prompt.lower()

    # Detect style
    colors = {
        'dark': ('#1a1a2e','#16213e','#e94560','#fff'),
        'green': ('#1b4332','#2d6a4f','#74c69d','#fff'),
        'blue': ('#023e8a','#0077b6','#90e0ef','#fff'),
        'red': ('#7b2d00','#c1440e','#ff9a3c','#fff'),
        'purple': ('#3a0ca3','#7209b7','#f72585','#fff'),
    }
    theme = 'blue'
    for c in colors:
        if c in p:
            theme = c
            break
    bg1, bg2, accent, text = colors[theme]

    # Detect type
    page_type = 'landing'
    if any(x in p for x in ['portfolio','personal','about me']): page_type = 'portfolio'
    elif any(x in p for x in ['shop','store','ecommerce','product']): page_type = 'store'
    elif any(x in p for x in ['blog','article','news']): page_type = 'blog'
    elif any(x in p for x in ['restaurant','food','cafe','menu']): page_type = 'restaurant'

    # Extract title hint
    words = re.findall(r'\b[A-Z][a-z]+\b', prompt)
    title = words[0] if words else 'MyWebsite'

    sections = {
        'landing': landing_sections(title, accent),
        'portfolio': portfolio_sections(title, accent),
        'store': store_sections(title, accent),
        'blog': blog_sections(title, accent),
        'restaurant': restaurant_sections(title, accent),
    }

    body = sections.get(page_type, sections['landing'])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
  *{{margin:0;padding:0;box-sizing:border-box;}}
  body{{font-family:'Segoe UI',sans-serif;background:{bg1};color:{text};}}
  header{{background:{bg2};padding:20px 40px;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;z-index:100;box-shadow:0 2px 10px rgba(0,0,0,0.3);}}
  header h1{{color:{accent};font-size:1.6rem;}}
  nav a{{color:{text};text-decoration:none;margin-left:20px;font-size:0.95rem;opacity:0.85;transition:opacity 0.2s;}}
  nav a:hover{{opacity:1;color:{accent};}}
  .hero{{background:linear-gradient(135deg,{bg1},{bg2});padding:100px 40px;text-align:center;}}
  .hero h2{{font-size:3rem;margin-bottom:20px;line-height:1.2;}}
  .hero p{{font-size:1.2rem;opacity:0.8;max-width:600px;margin:0 auto 30px;}}
  .btn{{background:{accent};color:#fff;padding:14px 32px;border:none;border-radius:30px;cursor:pointer;font-size:1rem;text-decoration:none;display:inline-block;transition:transform 0.2s,box-shadow 0.2s;}}
  .btn:hover{{transform:translateY(-2px);box-shadow:0 8px 20px rgba(0,0,0,0.3);}}
  section{{padding:80px 40px;max-width:1100px;margin:0 auto;}}
  h3{{font-size:2rem;margin-bottom:40px;color:{accent};text-align:center;}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px;}}
  .card{{background:{bg2};border-radius:16px;padding:28px;border:1px solid rgba(255,255,255,0.07);transition:transform 0.2s;}}
  .card:hover{{transform:translateY(-4px);}}
  .card h4{{font-size:1.2rem;margin-bottom:10px;color:{accent};}}
  .card p{{opacity:0.75;line-height:1.6;}}
  footer{{background:{bg2};text-align:center;padding:30px;opacity:0.7;font-size:0.9rem;margin-top:40px;}}
  @media(max-width:600px){{.hero h2{{font-size:2rem;}}header{{flex-direction:column;gap:10px;}}}}
</style>
</head>
<body>
{body}
</body>
</html>"""

def landing_sections(title, accent):
    return f"""
<header><h1>{title}</h1><nav><a href="#">Home</a><a href="#">Features</a><a href="#">Pricing</a><a href="#">Contact</a></nav></header>
<div class="hero">
  <h2>Welcome to <span style="color:{accent}">{title}</span></h2>
  <p>Build amazing digital experiences with our powerful platform. Fast, reliable, and beautiful.</p>
  <a href="#" class="btn">Get Started Free</a>
</div>
<section>
  <h3>Why Choose Us</h3>
  <div class="grid">
    <div class="card"><h4>⚡ Lightning Fast</h4><p>Optimized for performance with blazing speed and zero latency.</p></div>
    <div class="card"><h4>🔒 Secure</h4><p>Enterprise-grade security to keep your data safe at all times.</p></div>
    <div class="card"><h4>🎨 Beautiful</h4><p>Stunning designs crafted to impress your visitors and customers.</p></div>
    <div class="card"><h4>📱 Responsive</h4><p>Works perfectly on all devices and screen sizes.</p></div>
    <div class="card"><h4>🚀 Scalable</h4><p>Grows with your business from startup to enterprise.</p></div>
    <div class="card"><h4>💬 Support</h4><p>24/7 dedicated support team ready to help you succeed.</p></div>
  </div>
</section>
<footer>© 2024 {title}. All rights reserved.</footer>"""

def portfolio_sections(title, accent):
    return f"""
<header><h1>{title}</h1><nav><a href="#">About</a><a href="#">Work</a><a href="#">Skills</a><a href="#">Contact</a></nav></header>
<div class="hero">
  <h2>Hi, I'm <span style="color:{accent}">{title}</span></h2>
  <p>Creative developer & designer passionate about building beautiful digital experiences.</p>
  <a href="#" class="btn">View My Work</a>
</div>
<section>
  <h3>My Projects</h3>
  <div class="grid">
    <div class="card"><h4>🌐 Project Alpha</h4><p>A full-stack web application with modern UI and robust backend.</p></div>
    <div class="card"><h4>📱 Mobile App</h4><p>Cross-platform mobile app with 10k+ downloads on app stores.</p></div>
    <div class="card"><h4>🎨 Brand Design</h4><p>Complete brand identity design for a tech startup company.</p></div>
  </div>
</section>
<section>
  <h3>Skills</h3>
  <div class="grid">
    <div class="card"><h4>Frontend</h4><p>React, Vue, HTML, CSS, JavaScript, TypeScript</p></div>
    <div class="card"><h4>Backend</h4><p>Node.js, Python, Flask, Django, REST APIs</p></div>
    <div class="card"><h4>Tools</h4><p>Git, Docker, Figma, AWS, Firebase</p></div>
  </div>
</section>
<footer>© 2024 {title} Portfolio. Let's work together!</footer>"""

def store_sections(title, accent):
    return f"""
<header><h1>{title} Store</h1><nav><a href="#">Shop</a><a href="#">Categories</a><a href="#">Cart 🛒</a></nav></header>
<div class="hero">
  <h2>Shop at <span style="color:{accent}">{title}</span></h2>
  <p>Discover our curated collection of premium products at unbeatable prices.</p>
  <a href="#" class="btn">Shop Now</a>
</div>
<section>
  <h3>Featured Products</h3>
  <div class="grid">
    <div class="card"><h4>Product One</h4><p>Premium quality item. Perfect for everyday use.</p><br><strong style="color:{accent}">$29.99</strong></div>
    <div class="card"><h4>Product Two</h4><p>Best-seller! Limited stock available.</p><br><strong style="color:{accent}">$49.99</strong></div>
    <div class="card"><h4>Product Three</h4><p>New arrival. Customers love this one.</p><br><strong style="color:{accent}">$19.99</strong></div>
    <div class="card"><h4>Product Four</h4><p>Sale item — 30% off this week only!</p><br><strong style="color:{accent}">$14.99</strong></div>
  </div>
</section>
<footer>© 2024 {title}. Secure payments. Fast delivery.</footer>"""

def blog_sections(title, accent):
    return f"""
<header><h1>{title} Blog</h1><nav><a href="#">Home</a><a href="#">Articles</a><a href="#">About</a></nav></header>
<div class="hero">
  <h2>Welcome to <span style="color:{accent}">{title}</span></h2>
  <p>Insights, tutorials, and stories from our team of writers and thinkers.</p>
  <a href="#" class="btn">Read Articles</a>
</div>
<section>
  <h3>Latest Articles</h3>
  <div class="grid">
    <div class="card"><h4>Getting Started with AI</h4><p>A beginner's guide to artificial intelligence and machine learning concepts.</p><br><small style="color:{accent}">Dec 2024 · 5 min read</small></div>
    <div class="card"><h4>Web Dev in 2025</h4><p>Trends and technologies that will shape web development next year.</p><br><small style="color:{accent}">Dec 2024 · 7 min read</small></div>
    <div class="card"><h4>Design Systems</h4><p>How to build a consistent and scalable design system for your team.</p><br><small style="color:{accent}">Nov 2024 · 6 min read</small></div>
  </div>
</section>
<footer>© 2024 {title} Blog. Happy reading!</footer>"""

def restaurant_sections(title, accent):
    return f"""
<header><h1>{title}</h1><nav><a href="#">Menu</a><a href="#">About</a><a href="#">Reservations</a></nav></header>
<div class="hero">
  <h2>Welcome to <span style="color:{accent}">{title}</span></h2>
  <p>Experience the finest cuisine crafted with passion and the freshest ingredients.</p>
  <a href="#" class="btn">Reserve a Table</a>
</div>
<section>
  <h3>Our Menu</h3>
  <div class="grid">
    <div class="card"><h4>🥗 Starters</h4><p>Fresh garden salad, bruschetta, soup of the day, garlic bread.</p></div>
    <div class="card"><h4>🍝 Main Course</h4><p>Grilled salmon, pasta carbonara, ribeye steak, vegetarian risotto.</p></div>
    <div class="card"><h4>🍰 Desserts</h4><p>Tiramisu, crème brûlée, chocolate lava cake, seasonal sorbet.</p></div>
    <div class="card"><h4>🍷 Drinks</h4><p>Fine wines, craft cocktails, fresh juices, artisan coffee.</p></div>
  </div>
</section>
<footer>© 2024 {title}. Open daily 11am–11pm. Reservations recommended.</footer>"""

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
