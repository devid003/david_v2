"""Standalone member portal extracted from the Syndicate source project.
Uses the existing DB schema/database URL and member password hashes.
"""
import os, hmac, hashlib, secrets
from pathlib import Path
from starlette.applications import Starlette
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware import Middleware
from starlette.responses import HTMLResponse, RedirectResponse, PlainTextResponse
from starlette.routing import Route
from starlette.requests import Request
from dotenv import load_dotenv
import db

load_dotenv()
SECRET=os.getenv('SESSION_SECRET','').strip()
if len(SECRET)<32:
    raise RuntimeError('Set SESSION_SECRET to a random value of at least 32 characters.')

def check_pw(stored,password):
    try:
        algo,salt,want=stored.split('$',2)
        if algo!='pbkdf2': return False
        got=hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),120000).hex()
        return hmac.compare_digest(got,want)
    except Exception: return False

def page(title,body):
    return HTMLResponse(f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>body{{margin:0;background:#0b1020;color:#e9eefc;font:16px system-ui}}main{{max-width:900px;margin:7vh auto;padding:24px}}.card{{background:#151d31;border:1px solid #293550;border-radius:16px;padding:22px;margin:14px 0}}input,button{{padding:12px;border-radius:8px;border:1px solid #394866;background:#0d1425;color:#fff;margin:5px 0;width:100%;box-sizing:border-box}}button{{background:#5269e8;cursor:pointer}}a{{color:#9fb4ff}}.muted{{color:#aab5ce}}</style></head><body><main>{body}</main></body></html>''')

async def login(request:Request):
    if request.session.get('member'): return RedirectResponse('/portal',303)
    return page('Member Login','<div class="card"><h1>Member Portal</h1><p class="muted">Sign in with your existing member website credentials.</p>'+('<p style="color:#ffb4b4">'+request.query_params.get('error','')+'</p>' if request.query_params.get('error') else '')+'<form method="post"><label>Username</label><input name="username" required autocomplete="username"><label>Password</label><input name="password" type="password" required autocomplete="current-password"><button>Sign in</button></form><p class="muted">Account creation and Discord redeem-code validation remain managed by the original registration flow.</p></div>')

async def login_post(request:Request):
    form=await request.form(); username=str(form.get('username','')).strip(); password=str(form.get('password',''))
    u=db.get_web_user(username)
    if not u or not u.active or not check_pw(u.password_hash,password): return RedirectResponse('/?error=Invalid%20username%20or%20password',303)
    request.session.clear(); request.session['member']=u.username
    return RedirectResponse('/portal',303)

async def portal(request:Request):
    username=request.session.get('member')
    if not username:return RedirectResponse('/',303)
    u=db.get_web_user(username)
    if not u or not u.active: request.session.clear(); return RedirectResponse('/?error=Account%20inactive',303)
    vids=db.list_videos(True); resources=db.list_resources(True)
    cards=''.join(f'<div class="card"><h3>{v.title}</h3><p>{v.description or ""}</p></div>' for v in vids) or '<p class="muted">No tutorials are published yet.</p>'
    links=''.join(f'<div class="card"><h3>{r.name}</h3><p>{r.description or ""}</p><a href="{r.url}" rel="noopener noreferrer" target="_blank">Open resource</a></div>' for r in resources)
    return page('Member Portal',f'<h1>Welcome, {u.username}</h1><p class="muted">Standalone member portal</p><form method="post" action="/logout"><button>Sign out</button></form><h2>Tutorials</h2>{cards}<h2>Resources</h2>{links}')

async def logout(request:Request): request.session.clear(); return RedirectResponse('/',303)
async def health(request): return PlainTextResponse('ok')
app=Starlette(debug=False,routes=[Route('/',login,methods=['GET']),Route('/',login_post,methods=['POST']),Route('/portal',portal),Route('/logout',logout,methods=['POST']),Route('/health',health)],middleware=[Middleware(SessionMiddleware,secret_key=SECRET,same_site='lax',https_only=os.getenv('COOKIE_HTTPS','true').lower()=='true')])
