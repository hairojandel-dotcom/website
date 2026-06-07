from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify
from functools import wraps
import json, os, datetime, copy, urllib.request, urllib.error

app = Flask(__name__)
app.secret_key = 'multibrand-secret-2025'
DATA_FILE = 'data.json'

TEMPLATES_META = {
    'fashion': {
        'label': 'Fashion / Brand',
        'color': '#0a0a0a',
        'accent': '#f5f5f0',
        'hero_tag': 'Collection',
        'item_label': 'Produk',
        'item_plural': 'Koleksi',
        'section3_label': 'Lookbook',
        'contact_label': 'Studio',
    },
    'resto': {
        'label': 'Restoran / Cafe',
        'color': '#1a0a00',
        'accent': '#fff8f0',
        'hero_tag': 'Menu',
        'item_label': 'Menu',
        'item_plural': 'Menu',
        'section3_label': 'Galeri',
        'contact_label': 'Lokasi',
    },
    'agency': {
        'label': 'Agency / Studio',
        'color': '#050510',
        'accent': '#f0f0ff',
        'hero_tag': 'Services',
        'item_label': 'Layanan',
        'item_plural': 'Layanan',
        'section3_label': 'Portfolio',
        'contact_label': 'Kantor',
    },
    'portfolio': {
        'label': 'Portfolio / Personal',
        'color': '#0a0a0a',
        'accent': '#fffff0',
        'hero_tag': 'Works',
        'item_label': 'Project',
        'item_plural': 'Projects',
        'section3_label': 'Gallery',
        'contact_label': 'Contact',
    },
}

DEFAULT_DATA = {
    "template": "fashion",
    "brand": {
        "name": "NOIR",
        "tagline": "Dressed in Quiet Power.",
        "description": "Fashion stripped of excess. Every piece crafted with deliberate restraint.",
        "about_title": "Born from Restraint.",
        "about_body": "NOIR was founded on a single conviction: that true luxury is defined not by what is added, but by what is removed.\n\nWe source only from artisan mills in Italy and Japan.",
        "address": "Kemang, Jakarta Selatan",
        "hours": "Tue – Sat, 10:00 – 18:00",
        "email_display": "hello@yourbrand.com",
        "instagram": "@yourbrand",
        "whatsapp": "+62 812-0000-0000",
        "primary_color": "#0a0a0a",
        "accent_color": "#f5f5f0",
    },
    "discord": {
        "webhook_url": "",
        "enabled": False,
    },
    "admin": {
        "username": "admin",
        "password": "admin2025"
    },
    "items": [],
    "messages": [],
    "stats": {
        "stat1_value": "2020",
        "stat1_label": "Since",
        "stat2_value": "3",
        "stat2_label": "Countries",
        "stat3_value": "100%",
        "stat3_label": "Artisan",
    },
    "sections": {
        "show_section2": True,
        "show_section3": True,
        "show_about": True,
        "show_contact": True,
    },
    "gallery": [],
}

def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return copy.deepcopy(DEFAULT_DATA)
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        save_data(DEFAULT_DATA)
        return copy.deepcopy(DEFAULT_DATA)
    for k, v in DEFAULT_DATA.items():
        if k not in data:
            data[k] = copy.deepcopy(v)
        elif isinstance(v, dict):
            for sk, sv in v.items():
                if sk not in data[k]:
                    data[k][sk] = sv
    return data

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

def send_discord(webhook_url, data, name, email, message):
    if not webhook_url:
        return False
    brand = data['brand']['name']
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    color_hex = data['brand'].get('primary_color','#0a0a0a').lstrip('#')
    try:
        color_int = int(color_hex, 16)
    except:
        color_int = 0x0a0a0a
    now = datetime.datetime.now().strftime('%d %b %Y, %H:%M')
    payload = {
        "embeds": [{
            "title": f"📬 Pesan Baru — {brand}",
            "color": color_int,
            "fields": [
                {"name": "👤 Nama", "value": name, "inline": True},
                {"name": "📧 Email", "value": email, "inline": True},
                {"name": "💬 Pesan", "value": message[:1000], "inline": False},
            ],
            "footer": {"text": f"{brand} Website • {now}"},
            "thumbnail": {"url": "https://cdn-icons-png.flaticon.com/512/561/561127.png"}
        }]
    }
    try:
        req = urllib.request.Request(
            webhook_url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status in (200, 204)
    except:
        return False

# ─── CSS ────────────────────────────────────────────────────────

def get_public_css(primary, accent):
    return f"""
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Raleway:wght@200;300;400&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{{margin:0;padding:0;box-sizing:border-box}}
:root{{--black:{primary};--white:{accent};--gray-light:color-mix(in srgb,{accent} 80%,{primary});--gray-mid:color-mix(in srgb,{primary} 50%,{accent});--gray-dark:color-mix(in srgb,{primary} 80%,{accent});--font-display:'Cormorant Garamond',serif;--font-body:'Raleway',sans-serif}}
html{{scroll-behavior:smooth}}
body{{background:var(--white);color:var(--black);font-family:var(--font-body);font-weight:300}}
nav{{position:fixed;top:0;left:0;right:0;z-index:100;display:flex;justify-content:space-between;align-items:center;padding:2rem 4rem;background:transparent;transition:background .3s}}
nav.scrolled{{background:color-mix(in srgb,{accent} 95%,transparent);backdrop-filter:blur(8px)}}
.nav-logo{{font-family:var(--font-display);font-size:1.6rem;font-weight:600;letter-spacing:.3em;color:var(--black);text-decoration:none}}
.nav-links{{display:flex;gap:3rem;list-style:none}}
.nav-links a{{font-size:.7rem;letter-spacing:.25em;text-transform:uppercase;color:var(--black);text-decoration:none;position:relative}}
.nav-links a::after{{content:'';position:absolute;bottom:-2px;left:0;width:0;height:1px;background:var(--black);transition:width .4s}}
.nav-links a:hover::after{{width:100%}}
#hero{{height:100vh;display:grid;grid-template-columns:1fr 1fr;overflow:hidden}}
.hero-left{{background:var(--black);display:flex;flex-direction:column;justify-content:flex-end;padding:6rem 4rem}}
.hero-eyebrow{{font-size:.65rem;letter-spacing:.4em;text-transform:uppercase;color:var(--gray-mid);margin-bottom:2rem}}
.hero-title{{font-family:var(--font-display);font-size:clamp(3.5rem,7vw,6rem);font-weight:300;line-height:.95;color:var(--white);letter-spacing:-.02em}}
.hero-title em{{font-style:italic}}
.hero-right{{background:var(--gray-light);display:flex;flex-direction:column;justify-content:center;padding:6rem 4rem}}
.hero-desc{{font-size:.85rem;line-height:2;color:var(--gray-dark);max-width:320px;margin-bottom:3rem;letter-spacing:.05em}}
.btn-primary{{display:inline-block;font-size:.65rem;letter-spacing:.3em;text-transform:uppercase;color:var(--white);background:var(--black);padding:1rem 2.5rem;text-decoration:none;border:none;cursor:pointer;font-family:var(--font-body);transition:opacity .3s}}
.btn-primary:hover{{opacity:.8}}
#about{{min-height:80vh;display:grid;grid-template-columns:1fr 1.2fr;align-items:center}}
.about-visual{{height:100%;min-height:80vh;background:var(--black);display:flex;align-items:center;justify-content:center}}
.about-visual-inner{{width:60%;aspect-ratio:2/3;border:1px solid var(--gray-dark);display:flex;align-items:center;justify-content:center}}
.about-visual-text{{font-family:var(--font-display);font-size:.8rem;letter-spacing:.3em;color:var(--gray-mid);text-transform:uppercase}}
.about-content{{padding:6rem 5rem}}
.section-label{{font-size:.6rem;letter-spacing:.5em;text-transform:uppercase;color:var(--gray-mid);margin-bottom:2.5rem;display:flex;align-items:center;gap:1rem}}
.section-label::before{{content:'';display:inline-block;width:2rem;height:1px;background:var(--gray-mid)}}
.about-title{{font-family:var(--font-display);font-size:clamp(2rem,4vw,3.5rem);font-weight:300;line-height:1.1;margin-bottom:2.5rem}}
.about-title em{{font-style:italic}}
.about-body{{font-size:.82rem;line-height:2.2;color:var(--gray-dark);letter-spacing:.04em;max-width:420px;white-space:pre-line}}
.about-stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:2rem;margin-top:4rem;padding-top:3rem;border-top:1px solid var(--gray-light)}}
.stat-number{{font-family:var(--font-display);font-size:2.5rem;font-weight:300;line-height:1;margin-bottom:.5rem}}
.stat-label{{font-size:.6rem;letter-spacing:.25em;text-transform:uppercase;color:var(--gray-mid)}}
#section2{{padding:8rem 4rem;background:var(--white)}}
.section-header{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:5rem}}
.section-title{{font-family:var(--font-display);font-size:clamp(2.5rem,4vw,3.5rem);font-weight:300;letter-spacing:-.01em}}
.section-title em{{font-style:italic}}
.items-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:2px}}
.item-card{{position:relative;overflow:hidden;background:var(--gray-light);cursor:pointer}}
.item-img{{aspect-ratio:3/4;background:var(--gray-light);display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;transition:transform .7s}}
.item-card:hover .item-img{{transform:scale(1.04)}}
.item-img img{{width:100%;height:100%;object-fit:cover;position:absolute;top:0;left:0}}
.item-placeholder{{font-family:var(--font-display);font-size:.75rem;letter-spacing:.3em;color:var(--gray-mid);text-transform:uppercase;text-align:center;padding:1rem}}
.item-info{{padding:1.25rem 0}}
.item-name{{font-family:var(--font-display);font-size:1rem;font-weight:300;margin-bottom:.4rem;letter-spacing:.05em}}
.item-meta{{display:flex;justify-content:space-between;align-items:center}}
.item-price{{font-size:.75rem;letter-spacing:.15em;color:var(--gray-dark)}}
.item-tag{{font-size:.55rem;letter-spacing:.3em;text-transform:uppercase;color:var(--gray-mid);border:1px solid var(--gray-light);padding:3px 8px}}
.empty-section{{text-align:center;padding:6rem 2rem;grid-column:1/-1}}
.empty-section p{{font-family:var(--font-display);font-size:1.5rem;font-style:italic;color:var(--gray-mid)}}
#section3{{padding:8rem 4rem;background:var(--black)}}
.gallery-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:4px;margin-top:5rem}}
.gallery-item{{aspect-ratio:3/4;overflow:hidden;position:relative;background:var(--gray-dark);display:flex;align-items:center;justify-content:center}}
.gallery-item img{{width:100%;height:100%;object-fit:cover}}
.gallery-placeholder{{font-family:var(--font-display);font-size:.75rem;letter-spacing:.3em;color:var(--gray-mid);text-transform:uppercase}}
#contact{{background:var(--black);padding:8rem 4rem;display:grid;grid-template-columns:1fr 1fr;gap:6rem;align-items:start}}
.contact-title{{font-family:var(--font-display);font-size:clamp(2.5rem,5vw,4.5rem);font-weight:300;line-height:.95;color:var(--white);margin-bottom:2.5rem}}
.contact-title em{{font-style:italic}}
.contact-body{{font-size:.8rem;line-height:2;color:var(--gray-mid);max-width:340px;margin-bottom:3rem}}
.contact-details{{display:flex;flex-direction:column;gap:1rem}}
.contact-item{{display:flex;gap:1.5rem;align-items:baseline}}
.contact-item-label{{font-size:.55rem;letter-spacing:.4em;text-transform:uppercase;color:var(--gray-dark);min-width:70px}}
.contact-item-value{{font-size:.8rem;color:var(--gray-mid)}}
.contact-form{{display:flex;flex-direction:column;gap:0}}
.form-group{{position:relative;margin-bottom:2.5rem}}
.form-group input,.form-group textarea{{width:100%;background:transparent;border:none;border-bottom:1px solid var(--gray-dark);padding:.75rem 0;font-family:var(--font-body);font-size:.8rem;font-weight:300;color:var(--white);outline:none;resize:none;transition:border-color .3s}}
.form-group input:focus,.form-group textarea:focus{{border-color:var(--white)}}
.form-group label{{position:absolute;top:.75rem;left:0;font-size:.6rem;letter-spacing:.35em;text-transform:uppercase;color:var(--gray-dark);transition:all .3s;pointer-events:none}}
.form-group input:focus~label,.form-group input:not(:placeholder-shown)~label,.form-group textarea:focus~label,.form-group textarea:not(:placeholder-shown)~label{{top:-1rem;font-size:.55rem;color:var(--gray-mid)}}
.btn-submit{{align-self:flex-start;background:transparent;border:1px solid var(--gray-dark);color:var(--white);font-family:var(--font-body);font-size:.65rem;letter-spacing:.3em;text-transform:uppercase;padding:1rem 2.5rem;cursor:pointer;transition:all .4s;margin-top:1rem}}
.btn-submit:hover{{background:var(--white);color:var(--black);border-color:var(--white)}}
.alert{{padding:.75rem 1.5rem;font-size:.7rem;letter-spacing:.15em;text-transform:uppercase;margin-bottom:1.5rem}}
.alert-success{{background:rgba(255,255,255,.1);color:#aaa;border-left:2px solid #aaa}}
.alert-error{{background:rgba(200,0,0,.1);color:#c55;border-left:2px solid #c55}}
footer{{background:var(--black);border-top:1px solid rgba(255,255,255,.05);padding:2rem 4rem;display:flex;justify-content:space-between;align-items:center}}
.footer-copy{{font-size:.6rem;letter-spacing:.2em;color:var(--gray-dark);text-transform:uppercase}}
.footer-logo{{font-family:var(--font-display);font-size:1.2rem;font-weight:600;letter-spacing:.3em;color:var(--gray-dark)}}
.reveal{{opacity:0;transform:translateY(30px);transition:opacity .9s ease,transform .9s ease}}
.reveal.visible{{opacity:1;transform:translateY(0)}}
@media(max-width:768px){{nav{{padding:1.5rem 2rem}}.nav-links{{display:none}}#hero{{grid-template-columns:1fr}}.hero-right{{display:none}}#about{{grid-template-columns:1fr}}.about-visual{{min-height:40vh}}#section2,#section3{{padding:5rem 2rem}}#contact{{grid-template-columns:1fr;padding:5rem 2rem;gap:4rem}}footer{{padding:2rem}}}}
</style>"""

ADMIN_CSS = """
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
:root{--bg:#0f0f0f;--surface:#1a1a1a;--border:#2a2a2a;--text:#e8e8e3;--muted:#666;--accent:#f5f5f0;--danger:#c0392b;--success:#27ae60;--font:'Raleway',sans-serif}
body{background:var(--bg);color:var(--text);font-family:var(--font);font-weight:300;min-height:100vh;display:flex}
.sidebar{width:240px;background:var(--surface);border-right:1px solid var(--border);padding:2rem 0;position:fixed;top:0;bottom:0;overflow-y:auto;display:flex;flex-direction:column}
.sidebar-logo{font-family:'Cormorant Garamond',serif;font-size:1.4rem;font-weight:600;letter-spacing:.3em;color:var(--accent);padding:0 1.5rem 2rem;border-bottom:1px solid var(--border);margin-bottom:1rem}
.sidebar-logo span{display:block;font-family:'Raleway',sans-serif;font-size:.55rem;font-weight:300;letter-spacing:.3em;color:var(--muted);margin-top:.3rem;text-transform:uppercase}
.nav-item{display:flex;align-items:center;gap:.75rem;padding:.75rem 1.5rem;font-size:.7rem;letter-spacing:.15em;text-transform:uppercase;color:var(--muted);text-decoration:none;transition:all .2s;border-left:2px solid transparent}
.nav-item:hover{color:var(--accent);background:rgba(255,255,255,.03)}
.nav-item.active{color:var(--accent);border-left-color:var(--accent);background:rgba(255,255,255,.05)}
.nav-item svg{width:16px;height:16px;flex-shrink:0}
.sidebar-bottom{margin-top:auto;padding:1.5rem;border-top:1px solid var(--border)}
.main{margin-left:240px;flex:1;padding:2.5rem;min-height:100vh}
.page-header{margin-bottom:2rem;padding-bottom:1.5rem;border-bottom:1px solid var(--border)}
.page-title{font-family:'Cormorant Garamond',serif;font-size:2rem;font-weight:300;margin-bottom:.3rem}
.page-sub{font-size:.7rem;letter-spacing:.15em;text-transform:uppercase;color:var(--muted)}
.card{background:var(--surface);border:1px solid var(--border);padding:1.5rem;border-radius:2px;margin-bottom:1.5rem}
.card-title{font-size:.65rem;letter-spacing:.3em;text-transform:uppercase;color:var(--muted);margin-bottom:1.25rem;padding-bottom:.75rem;border-bottom:1px solid var(--border)}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-bottom:1rem}
.form-row.full{grid-template-columns:1fr}
.form-row.thirds{grid-template-columns:1fr 1fr 1fr}
.form-group{display:flex;flex-direction:column;gap:.4rem}
.form-group label{font-size:.6rem;letter-spacing:.25em;text-transform:uppercase;color:var(--muted)}
.form-group input,.form-group textarea,.form-group select{background:var(--bg);border:1px solid var(--border);color:var(--text);padding:.6rem .8rem;font-family:var(--font);font-size:.8rem;font-weight:300;outline:none;transition:border-color .2s;border-radius:1px}
.form-group input:focus,.form-group textarea:focus,.form-group select:focus{border-color:#444}
.form-group textarea{resize:vertical;min-height:80px}
.btn{display:inline-block;padding:.6rem 1.5rem;font-family:var(--font);font-size:.65rem;letter-spacing:.25em;text-transform:uppercase;border:none;cursor:pointer;transition:all .2s;text-decoration:none;border-radius:1px}
.btn-save{background:var(--accent);color:var(--bg)}
.btn-save:hover{background:#ccc}
.btn-danger{background:var(--danger);color:#fff}
.btn-danger:hover{background:#a93226}
.btn-outline{background:transparent;border:1px solid var(--border);color:var(--text)}
.btn-outline:hover{border-color:#555;background:rgba(255,255,255,.04)}
.btn-sm{padding:.4rem 1rem;font-size:.6rem}
.stats-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:2rem}
.stat-card{background:var(--surface);border:1px solid var(--border);padding:1.25rem;text-align:center}
.stat-card .num{font-family:'Cormorant Garamond',serif;font-size:2rem;font-weight:300;margin-bottom:.25rem}
.stat-card .lbl{font-size:.6rem;letter-spacing:.25em;text-transform:uppercase;color:var(--muted)}
.table{width:100%;border-collapse:collapse;font-size:.78rem}
.table th{font-size:.6rem;letter-spacing:.25em;text-transform:uppercase;color:var(--muted);padding:.75rem 1rem;border-bottom:1px solid var(--border);text-align:left;font-weight:400}
.table td{padding:.85rem 1rem;border-bottom:1px solid rgba(255,255,255,.04);vertical-align:middle}
.table tr:hover td{background:rgba(255,255,255,.02)}
.badge{display:inline-block;font-size:.55rem;letter-spacing:.2em;text-transform:uppercase;padding:3px 8px;border-radius:1px}
.badge-new{background:rgba(39,174,96,.15);color:#27ae60;border:1px solid rgba(39,174,96,.3)}
.badge-sale{background:rgba(192,57,43,.15);color:#c0392b;border:1px solid rgba(192,57,43,.3)}
.badge-default{background:rgba(255,255,255,.05);color:var(--muted);border:1px solid var(--border)}
.alert{padding:.75rem 1rem;font-size:.7rem;letter-spacing:.1em;margin-bottom:1.5rem;border-left:2px solid}
.alert-s{background:rgba(39,174,96,.1);color:#27ae60;border-color:#27ae60}
.alert-e{background:rgba(192,57,43,.1);color:#c0392b;border-color:#c0392b}
.modal-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.8);z-index:1000;align-items:center;justify-content:center}
.modal-overlay.open{display:flex}
.modal{background:var(--surface);border:1px solid var(--border);padding:2rem;max-width:500px;width:90%;max-height:80vh;overflow-y:auto}
.modal-title{font-family:'Cormorant Garamond',serif;font-size:1.5rem;font-weight:300;margin-bottom:1.5rem;padding-bottom:1rem;border-bottom:1px solid var(--border)}
.modal-close{float:right;background:none;border:none;color:var(--muted);cursor:pointer;font-size:1.2rem}
.template-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem;margin-bottom:1rem}
.template-card{border:2px solid var(--border);padding:1.25rem;cursor:pointer;transition:all .2s;border-radius:2px}
.template-card:hover{border-color:#555}
.template-card.selected{border-color:var(--accent);background:rgba(255,255,255,.03)}
.template-card-name{font-size:.75rem;letter-spacing:.2em;text-transform:uppercase;margin-bottom:.4rem}
.template-card-desc{font-size:.65rem;color:var(--muted)}
.color-preview{width:20px;height:20px;border-radius:50%;display:inline-block;border:1px solid var(--border);vertical-align:middle;margin-right:.5rem}
@media(max-width:768px){.sidebar{width:100%;position:relative;height:auto}.main{margin-left:0}.stats-grid{grid-template-columns:repeat(2,1fr)}}
</style>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;600&family=Raleway:wght@200;300;400&display=swap" rel="stylesheet">
"""

def admin_nav(active, data):
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    unread = sum(1 for m in data['messages'] if not m.get('read'))
    badge = f' <span style="background:#c0392b;color:#fff;font-size:.5rem;padding:2px 5px;border-radius:8px">{unread}</span>' if unread else ''
    items = [
        ('dashboard', '/admin', '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>', 'Dashboard'),
        ('brand', '/admin/brand', '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>', 'Brand & Template'),
        ('items', '/admin/items', '<rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/>', tmpl['item_plural']),
        ('gallery', '/admin/gallery', '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>', tmpl['section3_label']),
        ('messages', '/admin/messages', '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>', f'Pesan{badge}'),
        ('settings', '/admin/settings', '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>', 'Pengaturan'),
    ]
    html = ''
    for key, href, icon_path, label in items:
        cls = 'nav-item active' if active == key else 'nav-item'
        html += f'<a href="{href}" class="{cls}"><svg fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24"><{icon_path}></svg>{label}</a>'
    return html

def admin_layout(active, title, subtitle, content, flash_msg=None, flash_type='s'):
    data = load_data()
    nav = admin_nav(active, data)
    alert = f'<div class="alert alert-{flash_type}">{flash_msg}</div>' if flash_msg else ''
    return f"""<!DOCTYPE html><html lang="id"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>{title} — Admin</title>{ADMIN_CSS}</head>
<body>
<div class="sidebar">
  <div class="sidebar-logo">{data['brand']['name']}<span>Admin Panel</span></div>
  {nav}
  <div class="sidebar-bottom">
    <a href="/" target="_blank" class="btn btn-outline btn-sm" style="display:block;text-align:center;margin-bottom:.75rem">Lihat Website</a>
    <a href="/admin/logout" class="btn btn-outline btn-sm" style="display:block;text-align:center">Logout</a>
  </div>
</div>
<div class="main">
  <div class="page-header"><div class="page-title">{title}</div><div class="page-sub">{subtitle}</div></div>
  {alert}{content}
</div>
</body></html>"""

# ─── PUBLIC ROUTES ───────────────────────────────────────────────

@app.route('/')
def index():
    data = load_data()
    b = data['brand']
    s = data['stats']
    sc = data['sections']
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    primary = b.get('primary_color','#0a0a0a')
    accent = b.get('accent_color','#f5f5f0')
    msg_sent = request.args.get('sent') == '1'
    msg_error = request.args.get('error','')
    year = datetime.datetime.now().year

    items_html = ''
    if data['items']:
        for p in data['items']:
            img = f'<img src="{p["image"]}" alt="{p["name"]}">' if p.get('image') else f'<div class="item-placeholder">{p["name"][:10]}</div>'
            tag_html = f'<span class="item-tag">{p["tag"]}</span>' if p.get('tag') else ''
            items_html += f"""<div class="item-card reveal">
              <div class="item-img">{img}</div>
              <div class="item-info">
                <div class="item-name">{p['name']}</div>
                <div class="item-meta"><span class="item-price">{p.get('price','')}</span>{tag_html}</div>
              </div>
            </div>"""
    else:
        items_html = f'<div class="empty-section"><p>{tmpl["item_plural"]} coming soon.</p></div>'

    gallery_html = ''
    if data['gallery']:
        for g in data['gallery']:
            if g.get('url'):
                gallery_html += f'<div class="gallery-item reveal"><img src="{g["url"]}" alt="{g.get("caption","")}"></div>'
            else:
                gallery_html += f'<div class="gallery-item reveal"><div class="gallery-placeholder">{g.get("caption","")}</div></div>'
    else:
        gallery_html = '<div style="grid-column:1/-1;text-align:center;padding:4rem 0"><p style="font-family:\'Cormorant Garamond\',serif;font-style:italic;color:#3a3a38;font-size:1.5rem">Coming soon.</p></div>'

    sent_html = '<div class="alert alert-success">Pesan terkirim ✓</div>' if msg_sent else ''
    err_html = f'<div class="alert alert-error">{msg_error}</div>' if msg_error else ''

    about_section = ''
    if sc.get('show_about'):
        about_section = f"""<section id="about">
  <div class="about-visual"><div class="about-visual-inner"><span class="about-visual-text">{tmpl['section3_label']}</span></div></div>
  <div class="about-content">
    <div class="section-label reveal">Our Story</div>
    <h2 class="about-title reveal"><em>{b['about_title']}</em></h2>
    <p class="about-body reveal">{b['about_body']}</p>
    <div class="about-stats reveal">
      <div><div class="stat-number">{s['stat1_value']}</div><div class="stat-label">{s['stat1_label']}</div></div>
      <div><div class="stat-number">{s['stat2_value']}</div><div class="stat-label">{s['stat2_label']}</div></div>
      <div><div class="stat-number">{s['stat3_value']}</div><div class="stat-label">{s['stat3_label']}</div></div>
    </div>
  </div>
</section>"""

    section2 = ''
    if sc.get('show_section2', True):
        section2 = f"""<section id="section2">
  <div class="section-header reveal"><h2 class="section-title">Our <em>{tmpl['item_plural']}</em></h2></div>
  <div class="items-grid">{items_html}</div>
</section>"""

    section3 = ''
    if sc.get('show_section3', True):
        section3 = f"""<section id="section3">
  <div class="section-header reveal"><h2 class="section-title" style="color:var(--white)">{tmpl['section3_label']}</h2></div>
  <div class="gallery-grid">{gallery_html}</div>
</section>"""

    contact_section = ''
    if sc.get('show_contact', True):
        contact_section = f"""<section id="contact">
  <div class="contact-left reveal">
    <div class="section-label" style="color:#3a3a38">Get in Touch</div>
    <h2 class="contact-title"><em>Let's</em><br>Connect.</h2>
    <p class="contact-body">{b['description']}</p>
    <div class="contact-details">
      <div class="contact-item"><span class="contact-item-label">Email</span><span class="contact-item-value">{b['email_display']}</span></div>
      <div class="contact-item"><span class="contact-item-label">{tmpl['contact_label']}</span><span class="contact-item-value">{b['address']}</span></div>
      <div class="contact-item"><span class="contact-item-label">Hours</span><span class="contact-item-value">{b['hours']}</span></div>
      {'<div class="contact-item"><span class="contact-item-label">Instagram</span><span class="contact-item-value">'+b['instagram']+'</span></div>' if b.get('instagram') else ''}
      {'<div class="contact-item"><span class="contact-item-label">WhatsApp</span><span class="contact-item-value">'+b['whatsapp']+'</span></div>' if b.get('whatsapp') else ''}
    </div>
  </div>
  <div class="contact-right reveal">
    {sent_html}{err_html}
    <form method="POST" action="/contact">
      <div class="form-group"><input type="text" name="name" placeholder=" " required><label>Your Name</label></div>
      <div class="form-group"><input type="email" name="email" placeholder=" " required><label>Email Address</label></div>
      <div class="form-group"><textarea name="message" rows="4" placeholder=" " required></textarea><label>Message</label></div>
      <button type="submit" class="btn-submit">Send Message</button>
    </form>
  </div>
</section>"""

    nav_links = ''
    if sc.get('show_about'): nav_links += '<li><a href="#about">About</a></li>'
    if sc.get('show_section2', True): nav_links += f'<li><a href="#section2">{tmpl["item_plural"]}</a></li>'
    if sc.get('show_section3', True): nav_links += f'<li><a href="#section3">{tmpl["section3_label"]}</a></li>'
    if sc.get('show_contact', True): nav_links += '<li><a href="#contact">Contact</a></li>'

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{b['name']}</title>
{get_public_css(primary, accent)}
</head>
<body>
<nav id="navbar">
  <a href="#hero" class="nav-logo">{b['name']}</a>
  <ul class="nav-links">{nav_links}</ul>
</nav>
<section id="hero">
  <div class="hero-left">
    <p class="hero-eyebrow">{tmpl['hero_tag']} — {s['stat1_value']}</p>
    <h1 class="hero-title">{b['tagline']}</h1>
  </div>
  <div class="hero-right">
    <p class="hero-desc">{b['description']}</p>
    <a href="#section2" class="btn-primary">Explore</a>
  </div>
</section>
{about_section}
{section2}
{section3}
{contact_section}
<footer>
  <span class="footer-copy">&copy; {year} {b['name']}. All rights reserved.</span>
  <span class="footer-logo">{b['name']}</span>
</footer>
<script>
window.addEventListener('scroll',()=>document.getElementById('navbar').classList.toggle('scrolled',scrollY>80));
const obs=new IntersectionObserver(entries=>entries.forEach((e,i)=>{{if(e.isIntersecting)setTimeout(()=>e.target.classList.add('visible'),i*80)}}),{{threshold:.15}});
document.querySelectorAll('.reveal').forEach(el=>obs.observe(el));
</script>
</body>
</html>"""

@app.route('/contact', methods=['POST'])
def contact():
    data = load_data()
    name = request.form.get('name','').strip()
    email = request.form.get('email','').strip()
    message = request.form.get('message','').strip()
    if not name or not email or not message:
        return redirect(url_for('index', error='Semua field wajib diisi') + '#contact')
    entry = {
        'id': int(datetime.datetime.now().timestamp()),
        'name': name, 'email': email, 'message': message,
        'date': datetime.datetime.now().strftime('%d %b %Y, %H:%M'),
        'read': False
    }
    data['messages'].append(entry)
    save_data(data)
    if data['discord'].get('enabled') and data['discord'].get('webhook_url'):
        send_discord(data['discord']['webhook_url'], data, name, email, message)
    return redirect(url_for('index', sent='1') + '#contact')

# ─── ADMIN ROUTES ────────────────────────────────────────────────

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    error = ''
    if request.method == 'POST':
        data = load_data()
        u = request.form.get('username','').strip()
        p = request.form.get('password','').strip()
        if u == data['admin']['username'].strip() and p == data['admin']['password'].strip():
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        error = 'Username atau password salah.'
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>Login Admin</title>{ADMIN_CSS}</head>
<body style="display:flex;align-items:center;justify-content:center;min-height:100vh">
<div style="width:360px;padding:2.5rem;background:var(--surface);border:1px solid var(--border)">
  <div style="font-family:'Cormorant Garamond',serif;font-size:1.8rem;font-weight:600;letter-spacing:.3em;text-align:center;margin-bottom:.5rem">ADMIN</div>
  <div style="font-size:.6rem;letter-spacing:.3em;text-transform:uppercase;color:var(--muted);text-align:center;margin-bottom:2rem">Dashboard</div>
  {'<div class="alert alert-e">'+error+'</div>' if error else ''}
  <form method="POST">
    <div class="form-group" style="margin-bottom:1.25rem"><label>Username</label><input name="username" type="text" autocomplete="off"></div>
    <div class="form-group" style="margin-bottom:1.5rem"><label>Password</label><input name="password" type="password"></div>
    <button type="submit" class="btn btn-save" style="width:100%">Masuk</button>
  </form>
</div></body></html>"""

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/admin')
@login_required
def admin_dashboard():
    data = load_data()
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    total_i = len(data['items'])
    total_m = len(data['messages'])
    unread_m = sum(1 for m in data['messages'] if not m.get('read'))
    total_g = len(data['gallery'])
    recent = ''.join(f"""<div style="padding:.75rem 0;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center">
      <div><div style="font-size:.82rem;margin-bottom:.2rem{'font-weight:400' if not m.get('read') else ''}">{m['name']} <span style="color:var(--muted);font-size:.7rem">— {m['email']}</span></div>
      <div style="font-size:.75rem;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:400px">{m['message'][:80]}</div></div>
      <div style="font-size:.65rem;color:var(--muted);white-space:nowrap;margin-left:1rem">{m['date']}</div></div>""" for m in reversed(data['messages'][-5:]))
    content = f"""
<div class="stats-grid">
  <div class="stat-card"><div class="num">{total_i}</div><div class="lbl">{tmpl['item_plural']}</div></div>
  <div class="stat-card"><div class="num">{total_m}</div><div class="lbl">Total Pesan</div></div>
  <div class="stat-card"><div class="num" style="color:#c0392b">{unread_m}</div><div class="lbl">Belum Dibaca</div></div>
  <div class="stat-card"><div class="num">{total_g}</div><div class="lbl">{tmpl['section3_label']}</div></div>
</div>
<div class="card"><div class="card-title">Pesan Terbaru</div>
{recent or '<p style="font-size:.75rem;color:var(--muted);text-align:center;padding:2rem 0">Belum ada pesan.</p>'}
</div>"""
    return render_template_string(admin_layout('dashboard','Dashboard','Selamat datang di admin panel',content))

@app.route('/admin/brand', methods=['GET','POST'])
@login_required
def admin_brand():
    data = load_data()
    flash_msg = flash_type = None
    if request.method == 'POST':
        action = request.form.get('action','brand')
        if action == 'template':
            data['template'] = request.form.get('template','fashion')
            tmpl_meta = TEMPLATES_META.get(data['template'], TEMPLATES_META['fashion'])
            data['brand']['primary_color'] = tmpl_meta['color']
            data['brand']['accent_color'] = tmpl_meta['accent']
            flash_msg, flash_type = 'Template berhasil diubah!', 's'
        elif action == 'colors':
            data['brand']['primary_color'] = request.form.get('primary_color','#0a0a0a')
            data['brand']['accent_color'] = request.form.get('accent_color','#f5f5f0')
            flash_msg, flash_type = 'Warna disimpan.', 's'
        elif action == 'brand':
            for k in ['name','tagline','description','about_title','about_body','address','hours','email_display','instagram','whatsapp']:
                if k in request.form:
                    data['brand'][k] = request.form[k]
            flash_msg, flash_type = 'Konten brand disimpan.', 's'
        elif action == 'stats':
            for k in ['stat1_value','stat1_label','stat2_value','stat2_label','stat3_value','stat3_label']:
                if k in request.form:
                    data['stats'][k] = request.form[k]
            flash_msg, flash_type = 'Statistik disimpan.', 's'
        save_data(data)
    b = data['brand']
    s = data['stats']
    cur_tmpl = data.get('template','fashion')
    tmpl_opts = ''
    for key, meta in TEMPLATES_META.items():
        sel = 'selected' if key == cur_tmpl else ''
        tmpl_opts += f'<option value="{key}" {sel}>{meta["label"]}</option>'

    tmpl_cards = ''
    for key, meta in TEMPLATES_META.items():
        sel_cls = 'selected' if key == cur_tmpl else ''
        tmpl_cards += f"""<div class="template-card {sel_cls}" onclick="selectTemplate('{key}')">
          <div style="display:flex;align-items:center;margin-bottom:.5rem">
            <span class="color-preview" style="background:{meta['color']}"></span>
            <span class="color-preview" style="background:{meta['accent']}"></span>
          </div>
          <div class="template-card-name">{meta['label']}</div>
          <div class="template-card-desc">{meta['hero_tag']} · {meta['item_plural']} · {meta['section3_label']}</div>
        </div>"""

    content = f"""
<div class="card"><div class="card-title">Pilih Template</div>
<form method="POST" id="tmpl-form"><input type="hidden" name="action" value="template"><input type="hidden" name="template" id="tmpl-val" value="{cur_tmpl}">
<div class="template-grid">{tmpl_cards}</div>
<p style="font-size:.65rem;color:var(--muted);margin-bottom:1rem">Memilih template akan otomatis mengubah warna ke default template. Bisa di-custom lagi setelahnya.</p>
<button type="submit" class="btn btn-save">Terapkan Template</button>
</form></div>

<div class="card"><div class="card-title">Custom Warna</div>
<form method="POST">
<input type="hidden" name="action" value="colors">
<div class="form-row">
  <div class="form-group"><label>Warna Utama (Background Gelap)</label><div style="display:flex;gap:.5rem;align-items:center"><input type="color" name="primary_color" value="{b.get('primary_color','#0a0a0a')}" style="width:50px;height:38px;padding:2px;cursor:pointer"><input type="text" name="primary_color_text" value="{b.get('primary_color','#0a0a0a')}" style="flex:1" oninput="this.previousElementSibling.value=this.value"></div></div>
  <div class="form-group"><label>Warna Terang (Background Terang)</label><div style="display:flex;gap:.5rem;align-items:center"><input type="color" name="accent_color" value="{b.get('accent_color','#f5f5f0')}" style="width:50px;height:38px;padding:2px;cursor:pointer"><input type="text" name="accent_color_text" value="{b.get('accent_color','#f5f5f0')}" style="flex:1" oninput="this.previousElementSibling.value=this.value"></div></div>
</div>
<button type="submit" class="btn btn-save">Simpan Warna</button>
</form></div>

<div class="card"><div class="card-title">Konten Brand</div>
<form method="POST"><input type="hidden" name="action" value="brand">
  <div class="form-row"><div class="form-group"><label>Nama Brand</label><input name="name" value="{b['name']}"></div>
  <div class="form-group"><label>Tagline Hero</label><input name="tagline" value="{b['tagline']}"></div></div>
  <div class="form-row full"><div class="form-group"><label>Deskripsi</label><textarea name="description">{b['description']}</textarea></div></div>
  <div class="form-row"><div class="form-group"><label>Judul About</label><input name="about_title" value="{b['about_title']}"></div></div>
  <div class="form-row full"><div class="form-group"><label>Teks About</label><textarea name="about_body" style="min-height:120px">{b['about_body']}</textarea></div></div>
  <div class="form-row"><div class="form-group"><label>Email Tampilan</label><input name="email_display" value="{b['email_display']}"></div>
  <div class="form-group"><label>Alamat / Lokasi</label><input name="address" value="{b['address']}"></div></div>
  <div class="form-row"><div class="form-group"><label>Jam Operasional</label><input name="hours" value="{b['hours']}"></div>
  <div class="form-group"><label>Instagram</label><input name="instagram" value="{b.get('instagram','')}"></div></div>
  <div class="form-row"><div class="form-group"><label>WhatsApp</label><input name="whatsapp" value="{b.get('whatsapp','')}"></div></div>
  <button type="submit" class="btn btn-save" style="margin-top:.5rem">Simpan Konten</button>
</form></div>

<div class="card"><div class="card-title">Statistik (Section About)</div>
<form method="POST"><input type="hidden" name="action" value="stats">
  <div class="form-row thirds">
    <div class="form-group"><label>Nilai 1</label><input name="stat1_value" value="{s['stat1_value']}"></div>
    <div class="form-group"><label>Nilai 2</label><input name="stat2_value" value="{s['stat2_value']}"></div>
    <div class="form-group"><label>Nilai 3</label><input name="stat3_value" value="{s['stat3_value']}"></div>
  </div>
  <div class="form-row thirds">
    <div class="form-group"><label>Label 1</label><input name="stat1_label" value="{s['stat1_label']}"></div>
    <div class="form-group"><label>Label 2</label><input name="stat2_label" value="{s['stat2_label']}"></div>
    <div class="form-group"><label>Label 3</label><input name="stat3_label" value="{s['stat3_label']}"></div>
  </div>
  <button type="submit" class="btn btn-save">Simpan Statistik</button>
</form></div>

<script>
function selectTemplate(key) {{
  document.getElementById('tmpl-val').value = key;
  document.querySelectorAll('.template-card').forEach(c => c.classList.remove('selected'));
  event.currentTarget.classList.add('selected');
}}
</script>"""
    return render_template_string(admin_layout('brand','Brand & Template','Kelola identitas dan tampilan website',content,flash_msg,flash_type or 's'))

@app.route('/admin/items')
@login_required
def admin_items():
    data = load_data()
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    rows = ''.join(f"""<tr>
      <td><strong style="font-size:.82rem">{p['name']}</strong></td>
      <td>{p.get('price','—')}</td>
      <td><span class="badge badge-default">{p.get('tag','—')}</span></td>
      <td style="font-size:.7rem;color:var(--muted)">{p.get('description','')[:40]}{'...' if len(p.get('description',''))>40 else ''}</td>
      <td style="white-space:nowrap">
        <a href="/admin/items/{p['id']}/edit" class="btn btn-outline btn-sm">Edit</a>
        <a href="/admin/items/{p['id']}/delete" class="btn btn-danger btn-sm" onclick="return confirm('Hapus?')">Hapus</a>
      </td></tr>""" for p in data['items'])
    content = f"""
<div style="margin-bottom:1.5rem"><a href="/admin/items/new" class="btn btn-save">+ Tambah {tmpl['item_label']}</a></div>
<div class="card"><div class="card-title">{tmpl['item_plural']} ({len(data['items'])})</div>
{'<table class="table"><thead><tr><th>Nama</th><th>Harga</th><th>Tag</th><th>Deskripsi</th><th>Aksi</th></tr></thead><tbody>'+rows+'</tbody></table>' if data['items'] else f'<p style="font-size:.8rem;color:var(--muted);text-align:center;padding:2rem">Belum ada {tmpl["item_label"].lower()}.</p>'}
</div>"""
    return render_template_string(admin_layout('items',tmpl['item_plural'],f'Kelola {tmpl["item_plural"].lower()}',content))

def _item_form(tmpl, p=None):
    v = p or {'name':'','price':'','tag':'','description':'','image':''}
    tags = ['','New','Bestseller','Limited','Sale','Sold Out','Featured']
    opts = ''.join(f'<option value="{t}" {"selected" if v.get("tag")==t else ""}>{t or "— Tanpa Tag —"}</option>' for t in tags)
    return f"""<div class="card"><form method="POST" id="item-form">
  <div class="form-row"><div class="form-group"><label>Nama {tmpl['item_label']}</label><input name="name" id="i-name" value="{v['name']}" required></div>
  <div class="form-group"><label>Harga / Info</label><input name="price" id="i-price" value="{v.get('price','')}"></div></div>
  <div class="form-row"><div class="form-group"><label>Tag</label><select name="tag" id="i-tag">{opts}</select></div>
  <div class="form-group"><label>URL Gambar (opsional)</label><input name="image" value="{v.get('image','')}"></div></div>
  <div class="form-row full"><div class="form-group">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.4rem">
      <label style="margin-bottom:0">Deskripsi</label>
      <button type="button" onclick="generateDesc()" class="btn btn-outline btn-sm" id="ai-btn" style="font-size:.58rem">✦ Generate AI</button>
    </div>
    <textarea name="description" id="i-desc">{v.get('description','')}</textarea>
    <div id="ai-status" style="font-size:.6rem;color:var(--muted);margin-top:.3rem;letter-spacing:.1em;min-height:1rem"></div>
  </div></div>
  <div style="display:flex;gap:1rem;margin-top:1rem">
    <button type="submit" class="btn btn-save">Simpan</button>
    <a href="/admin/items" class="btn btn-outline">Batal</a>
  </div>
</form></div>
<script>
async function generateDesc() {{
  const name = document.getElementById('i-name').value.trim();
  if (!name) {{ alert('Isi nama dulu!'); return; }}
  const btn = document.getElementById('ai-btn');
  const status = document.getElementById('ai-status');
  btn.disabled = true; btn.textContent = '⏳ Loading...';
  status.textContent = 'Menghubungi AI...'; status.style.color = 'var(--muted)';
  try {{
    const res = await fetch('/admin/ai/generate', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{name, price: document.getElementById('i-price').value, tag: document.getElementById('i-tag').value}})
    }});
    const d = await res.json();
    if (d.description) {{
      document.getElementById('i-desc').value = d.description;
      status.textContent = '✓ Berhasil di-generate!'; status.style.color = '#27ae60';
    }} else {{
      status.textContent = '✗ ' + (d.error || 'Gagal'); status.style.color = '#c0392b';
    }}
  }} catch(e) {{
    status.textContent = '✗ Gagal terhubung'; status.style.color = '#c0392b';
  }} finally {{
    btn.disabled = false; btn.textContent = '✦ Generate AI';
  }}
}}
</script>"""

@app.route('/admin/items/new', methods=['GET','POST'])
@login_required
def admin_item_new():
    data = load_data()
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    if request.method == 'POST':
        new_id = max((p['id'] for p in data['items']), default=0) + 1
        data['items'].append({
            'id': new_id,
            'name': request.form.get('name',''),
            'price': request.form.get('price',''),
            'tag': request.form.get('tag',''),
            'description': request.form.get('description',''),
            'image': request.form.get('image',''),
        })
        save_data(data)
        return redirect(url_for('admin_items'))
    return render_template_string(admin_layout('items',f'Tambah {tmpl["item_label"]}','Item baru',_item_form(tmpl)))

@app.route('/admin/items/<int:pid>/edit', methods=['GET','POST'])
@login_required
def admin_item_edit(pid):
    data = load_data()
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    p = next((x for x in data['items'] if x['id'] == pid), None)
    if not p: return redirect(url_for('admin_items'))
    if request.method == 'POST':
        p.update({'name': request.form.get('name',''), 'price': request.form.get('price',''),
                  'tag': request.form.get('tag',''), 'description': request.form.get('description',''),
                  'image': request.form.get('image','')})
        save_data(data)
        return redirect(url_for('admin_items'))
    return render_template_string(admin_layout('items',f'Edit {tmpl["item_label"]}',p['name'],_item_form(tmpl, p)))

@app.route('/admin/items/<int:pid>/delete')
@login_required
def admin_item_delete(pid):
    data = load_data()
    data['items'] = [p for p in data['items'] if p['id'] != pid]
    save_data(data)
    return redirect(url_for('admin_items'))

@app.route('/admin/gallery', methods=['GET','POST'])
@login_required
def admin_gallery():
    data = load_data()
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])
    flash_msg = flash_type = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            data['gallery'].append({'id': int(datetime.datetime.now().timestamp()*1000), 'url': request.form.get('url',''), 'caption': request.form.get('caption','')})
            save_data(data)
            flash_msg, flash_type = 'Foto ditambahkan.', 's'
        elif action == 'delete':
            lid = int(request.form.get('lid', 0))
            data['gallery'] = [l for l in data['gallery'] if l['id'] != lid]
            save_data(data)
            flash_msg, flash_type = 'Foto dihapus.', 's'
    rows = ''.join(f"""<tr>
      <td style="width:60px">{'<img src="'+l["url"]+'" style="width:50px;height:60px;object-fit:cover">' if l.get('url') else '<div style="width:50px;height:60px;background:var(--border)"></div>'}</td>
      <td style="font-size:.78rem">{l.get('caption','')}</td>
      <td style="font-size:.7rem;color:var(--muted);max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{l.get('url','—')}</td>
      <td><form method="POST" style="display:inline"><input type="hidden" name="action" value="delete"><input type="hidden" name="lid" value="{l['id']}"><button type="submit" class="btn btn-danger btn-sm" onclick="return confirm('Hapus?')">Hapus</button></form></td>
    </tr>""" for l in data['gallery'])
    content = f"""
<div class="card"><div class="card-title">Tambah Foto {tmpl['section3_label']}</div>
<form method="POST"><input type="hidden" name="action" value="add">
  <div class="form-row"><div class="form-group"><label>URL Gambar</label><input name="url" placeholder="https://..."></div>
  <div class="form-group"><label>Caption</label><input name="caption" placeholder="Keterangan foto"></div></div>
  <button type="submit" class="btn btn-save" style="margin-top:.5rem">+ Tambah</button>
</form></div>
<div class="card"><div class="card-title">{tmpl['section3_label']} ({len(data['gallery'])})</div>
{'<table class="table"><thead><tr><th>Preview</th><th>Caption</th><th>URL</th><th>Aksi</th></tr></thead><tbody>'+rows+'</tbody></table>' if data['gallery'] else '<p style="font-size:.8rem;color:var(--muted);text-align:center;padding:2rem">Belum ada foto.</p>'}
</div>"""
    return render_template_string(admin_layout('gallery',tmpl['section3_label'],f'Kelola galeri {tmpl["section3_label"].lower()}',content,flash_msg,flash_type or 's'))

@app.route('/admin/messages')
@login_required
def admin_messages():
    data = load_data()
    for m in data['messages']:
        m['read'] = True
    save_data(data)
    rows = ''.join(f"""<tr>
      <td style="font-size:.82rem">{m['name']}</td>
      <td style="font-size:.78rem;color:var(--muted)">{m['email']}</td>
      <td style="font-size:.75rem;max-width:300px">{m['message'][:80]}{'...' if len(m['message'])>80 else ''}</td>
      <td style="font-size:.7rem;color:var(--muted);white-space:nowrap">{m['date']}</td>
      <td><button onclick="showMsg({m['id']})" class="btn btn-outline btn-sm">Baca</button>
      <a href="/admin/messages/{m['id']}/delete" class="btn btn-danger btn-sm" onclick="return confirm('Hapus?')">Hapus</a></td>
    </tr>""" for m in reversed(data['messages']))
    modals = ''.join(f"""<div id="modal-{m['id']}" class="modal-overlay" onclick="if(event.target===this)this.classList.remove('open')">
      <div class="modal"><div class="modal-title"><button class="modal-close" onclick="document.getElementById('modal-{m["id"]}').classList.remove('open')">✕</button>Pesan dari {m['name']}</div>
      <div style="font-size:.7rem;color:var(--muted);margin-bottom:1.5rem">{m['email']} · {m['date']}</div>
      <div style="font-size:.82rem;line-height:2;white-space:pre-wrap">{m['message']}</div>
      <div style="margin-top:1.5rem"><a href="mailto:{m['email']}" class="btn btn-save btn-sm">Balas via Email</a></div>
    </div></div>""" for m in data['messages'])
    content = f"""
<div class="card"><div class="card-title">Semua Pesan ({len(data['messages'])})</div>
{'<table class="table"><thead><tr><th>Nama</th><th>Email</th><th>Pesan</th><th>Tanggal</th><th>Aksi</th></tr></thead><tbody>'+rows+'</tbody></table>' if data['messages'] else '<p style="font-size:.8rem;color:var(--muted);text-align:center;padding:2rem">Belum ada pesan masuk.</p>'}
</div>{modals}
<script>function showMsg(id){{document.getElementById('modal-'+id).classList.add('open')}}</script>"""
    return render_template_string(admin_layout('messages','Pesan Masuk','Semua pesan dari pengunjung',content))

@app.route('/admin/messages/<int:mid>/delete')
@login_required
def admin_message_delete(mid):
    data = load_data()
    data['messages'] = [m for m in data['messages'] if m['id'] != mid]
    save_data(data)
    return redirect(url_for('admin_messages'))

@app.route('/admin/settings', methods=['GET','POST'])
@login_required
def admin_settings():
    data = load_data()
    flash_msg = flash_type = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'discord':
            data['discord']['webhook_url'] = request.form.get('webhook_url','')
            data['discord']['enabled'] = 'enabled' in request.form
            flash_msg, flash_type = 'Pengaturan Discord disimpan.', 's'
        elif action == 'sections':
            data['sections'] = {
                'show_about': 'show_about' in request.form,
                'show_section2': 'show_section2' in request.form,
                'show_section3': 'show_section3' in request.form,
                'show_contact': 'show_contact' in request.form,
            }
            flash_msg, flash_type = 'Visibilitas seksi disimpan.', 's'
        elif action == 'admin':
            new_pass = request.form.get('new_password','')
            confirm = request.form.get('confirm_password','')
            if new_pass and new_pass == confirm:
                data['admin']['username'] = request.form.get('username','admin')
                data['admin']['password'] = new_pass
                flash_msg, flash_type = 'Kredensial diperbarui.', 's'
            elif new_pass != confirm:
                flash_msg, flash_type = 'Password tidak cocok.', 'e'
            else:
                data['admin']['username'] = request.form.get('username','admin')
                flash_msg, flash_type = 'Username diperbarui.', 's'
        save_data(data)

    sc = data['sections']
    def chk(k): return 'checked' if sc.get(k, True) else ''
    d_enabled = 'checked' if data['discord'].get('enabled') else ''
    tmpl = TEMPLATES_META.get(data.get('template','fashion'), TEMPLATES_META['fashion'])

    content = f"""
<div class="card"><div class="card-title">Notifikasi Discord</div>
<form method="POST"><input type="hidden" name="action" value="discord">
  <p style="font-size:.72rem;color:var(--muted);margin-bottom:1.25rem;line-height:1.8">
    Setiap pesan dari pengunjung akan dikirim ke Discord channel sebagai embed cantik.<br>
    Cara dapat Webhook URL: Discord → Channel Settings → Integrations → Webhooks → New Webhook → Copy URL.
  </p>
  <div class="form-row full"><div class="form-group"><label>Webhook URL</label>
    <input name="webhook_url" value="{data['discord'].get('webhook_url','')}" placeholder="https://discord.com/api/webhooks/..."></div></div>
  <div style="display:flex;align-items:center;gap:.75rem;margin-bottom:1rem">
    <input type="checkbox" name="enabled" id="dc-enabled" {d_enabled} style="width:16px;height:16px">
    <label for="dc-enabled" style="font-size:.75rem;cursor:pointer">Aktifkan notifikasi Discord</label>
  </div>
  <button type="submit" class="btn btn-save">Simpan</button>
</form></div>

<div class="card"><div class="card-title">Visibilitas Seksi Website</div>
<form method="POST"><input type="hidden" name="action" value="sections">
  <div style="display:flex;flex-direction:column;gap:.75rem;margin-bottom:1.25rem">
    <label style="display:flex;align-items:center;gap:.75rem;font-size:.78rem;cursor:pointer"><input type="checkbox" name="show_about" {chk('show_about')} style="width:16px;height:16px"> Tampilkan seksi About</label>
    <label style="display:flex;align-items:center;gap:.75rem;font-size:.78rem;cursor:pointer"><input type="checkbox" name="show_section2" {chk('show_section2')} style="width:16px;height:16px"> Tampilkan seksi {tmpl['item_plural']}</label>
    <label style="display:flex;align-items:center;gap:.75rem;font-size:.78rem;cursor:pointer"><input type="checkbox" name="show_section3" {chk('show_section3')} style="width:16px;height:16px"> Tampilkan seksi {tmpl['section3_label']}</label>
    <label style="display:flex;align-items:center;gap:.75rem;font-size:.78rem;cursor:pointer"><input type="checkbox" name="show_contact" {chk('show_contact')} style="width:16px;height:16px"> Tampilkan seksi Contact</label>
  </div>
  <button type="submit" class="btn btn-save">Simpan</button>
</form></div>

<div class="card"><div class="card-title">Kredensial Admin</div>
<form method="POST"><input type="hidden" name="action" value="admin">
  <div class="form-row"><div class="form-group"><label>Username</label><input name="username" value="{data['admin']['username']}"></div></div>
  <div class="form-row"><div class="form-group"><label>Password Baru</label><input name="new_password" type="password" placeholder="Kosongkan jika tidak ingin ubah"></div>
  <div class="form-group"><label>Konfirmasi Password</label><input name="confirm_password" type="password"></div></div>
  <button type="submit" class="btn btn-save">Update</button>
</form></div>"""
    return render_template_string(admin_layout('settings','Pengaturan','Konfigurasi sistem',content,flash_msg,flash_type or 's'))

@app.route('/admin/ai/generate', methods=['POST'])
@login_required
def ai_generate():
    data = load_data()
    name = request.json.get('name','').strip()
    price = request.json.get('price','').strip()
    tag = request.json.get('tag','').strip()
    if not name:
        return jsonify({'error': 'Nama kosong'}), 400
    brand = data['brand']['name']
    tmpl_key = data.get('template','fashion')
    tmpl = TEMPLATES_META.get(tmpl_key, TEMPLATES_META['fashion'])
    prompt = f"""You are a copywriter for {brand}, a {tmpl['label']} brand.
Write a short, elegant description (2-3 sentences, max 80 words) in English for:
- Name: {name}
- Price/Info: {price or 'not specified'}
- Tag: {tag or 'none'}
Style: sophisticated, minimalist, confident. Just write the description, no preamble."""
    try:
        payload = json.dumps({
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1000,
            "messages": [{"role": "user", "content": prompt}]
        }).encode('utf-8')
        req = urllib.request.Request(
            'https://api.anthropic.com/v1/messages',
            data=payload,
            headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'},
            method='POST'
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            result = json.loads(r.read().decode('utf-8'))
        return jsonify({'description': result['content'][0]['text'].strip()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("  Website berjalan di: http://localhost:5000")
    print("  Admin panel:         http://localhost:5000/admin/login")
    print("  Username:            admin")
    print("  Password:            admin2025")
    print("=" * 50)
    app.run(debug=True, port=5000)
