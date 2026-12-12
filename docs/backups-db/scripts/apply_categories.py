"""Ajoute les 11 rayons de 0027 (décision de Fresnel, 2026-10-17). Idempotent : ne touche jamais un rayon existant."""
import io, json, re, sys, urllib.request

env = {}
for l in io.open(sys.argv[1], encoding="utf-8").read().splitlines():
    if l and not l.startswith("#") and "=" in l:
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip("\"'")
URL, KEY = env["NEXT_PUBLIC_SUPABASE_URL"], env["SUPABASE_SERVICE_ROLE_KEY"]
APPLY = sys.argv[3] == "--apply"

sql = io.open(sys.argv[2], encoding="utf-8").read()
rows = [
    {"id": m[1], "label_fr": m[2].replace("''", "'"), "label_en": m[3].replace("''", "'"), "bg": m[4], "sort": int(m[5])}
    for m in re.finditer(r"\('([a-z-]+)','((?:[^']|'')+)','((?:[^']|'')+)','(#[0-9A-Fa-f]{6})',(\d+)\)", sql)
]
assert len(rows) == 11, len(rows)


def call(method, path, body=None, prefer=None):
    req = urllib.request.Request(f"{URL}/rest/v1/{path}", method=method, data=json.dumps(body).encode() if body is not None else None)
    req.add_header("apikey", KEY)
    req.add_header("Authorization", "Bearer " + KEY)
    req.add_header("Content-Type", "application/json")
    if prefer:
        req.add_header("Prefer", prefer)
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


before = call("GET", "categories?select=id,label_fr,sort&order=sort")
print("avant :", [c["id"] for c in before])
clash = [r["id"] for r in rows if r["id"] in {c["id"] for c in before}]
print("déjà présents (ignorés) :", clash)
if not APPLY:
    sys.exit(0)
res = call("POST", "categories?on_conflict=id", rows, prefer="resolution=ignore-duplicates,return=representation")
print("insérés :", [r["id"] for r in (res or [])])
after = call("GET", "categories?select=id,label_fr,sort&order=sort")
print("après :", [c["id"] for c in after])
