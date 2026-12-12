"""Publication EN BASE de la règle « défaut ou erreur : qui paie » (validée par Fresnel le 2026-10-17).
Usage : publish_regle.py <repo> <env> <backup.json> <date ISO AAAA-MM-JJ> --dry|--apply
Garde-fous : chaque texte actuel doit être celui attendu (graine, ou version écrite par Kody le 2026-10-15) ; sinon ARRÊT sans rien écrire."""
import io, json, re, sys, datetime, urllib.request

repo, env_path, backup_path, date_iso, mode = sys.argv[1:6]
APPLY = mode == "--apply"
sys.argv = [sys.argv[0], repo]  # pour le code partagé (rd/wr/rep utilisent argv[1] comme racine)

src = io.open(repo + "/../AppData/Local/Temp/x", "w") if False else None
SHARED = io.open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "apply_regle.py"), encoding="utf-8").read()
head = SHARED.split("# ---------------- 1. assistant.json")[0]
body = SHARED[SHARED.index("def page_edits(lang, T):"): SHARED.index("\n\nfor f, sql in")]
exec(head, globals())
exec(body, globals())

env = {}
for l in io.open(env_path, encoding="utf-8").read().splitlines():
    if l and not l.startswith("#") and "=" in l:
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip("\"'")
URL, KEY = env["NEXT_PUBLIC_SUPABASE_URL"], env["SUPABASE_SERVICE_ROLE_KEY"]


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


def die(msg):
    print("ARRÊT :", msg)
    sys.exit(2)


d = datetime.date.fromisoformat(date_iso)
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
DATE_FR = nb(f"Ces règles s'appliquent aux commandes passées à partir du {d.day} {MONTHS[d.month - 1]} {d.year}.")
DATE_EN = f"These rules apply to orders placed from {d.day} {MONTHS_EN[d.month - 1]} {d.year}."

# ---------- lecture + sauvegarde ----------
kb = {r["id"][-2:]: r for r in call("GET", "kb?id=in.(5eed0000-0000-4000-8000-000000000011,5eed0000-0000-4000-8000-000000000004)&select=id,tag,title,text,keywords,active,status,source,updated_at")}
pages = {(r["slug"], r["locale"]): r for r in call("GET", "pages?slug=in.(livraison-retours,cgv)&select=slug,locale,title,body_md,updated_at")}
if set(kb) != {"11", "04"} or len(pages) != 4:
    die("lignes attendues introuvables")
io.open(backup_path, "w", encoding="utf-8").write(json.dumps({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "kb": list(kb.values()), "pages": [pages[k] for k in pages]}, ensure_ascii=False, indent=2))

plan = []
# --- KB 0011 : texte actuel = graine d'origine ---
k11 = kb["11"]
t11 = k11["text"].replace("\r\n", "\n")
if not t11.startswith("Si un produit a un défaut ou ne correspond pas à votre commande, écrivez-nous sur WhatsApp") or "à notre charge, où que vous soyez au Bénin" not in t11:
    die("fiche 0011 : texte actuel différent de la graine d'origine")
K11_BASE = nb(
    "Si un produit a un défaut, est abîmé ou ne correspond pas à votre commande, écrivez-nous sur WhatsApp ou via le formulaire de contact, avec une photo et votre numéro de commande (WX-…), dans les 48 h qui suivent la réception. Nous échangeons le produit ou nous vous remboursons son prix, mais les frais de retour et de livraison restent à votre charge. Si vous le remarquez devant le livreur à la remise{PAREN}, dites-le-lui : il reprend le produit et les frais de livraison payés sont remboursés. Si un défaut n'apparaît qu'à l'usage, écrivez-nous aussi : l'équipe examine votre demande, et les frais de retour et de livraison restent à votre charge. Nous vérifions chaque produit avant l'envoi. Un défaut causé par le client (chute, choc, liquide, mauvaise utilisation) n'est ni échangé ni remboursé. Un produit d'hygiène descellé est lui aussi repris s'il a un défaut."
)
n11 = K11_BASE.replace("{PAREN}", " (vous pouvez ouvrir le colis devant lui)")
trimmed = False
if len(n11) > 900:
    n11 = K11_BASE.replace("{PAREN}", "")
    trimmed = True
if len(n11) > 900:
    die(f"fiche 0011 : {len(n11)} caractères > 900")
kw11 = k11["keywords"] if "qui paie" in k11["keywords"] else k11["keywords"].rstrip() + " frais de livraison remboursés devant le livreur ouvrir le colis qui paie"
plan.append(("kb", "id=eq." + k11["id"], {"text": n11, "keywords": kw11}, f"fiche 0011 : {len(t11)}c -> {len(n11)}c" + (" (parenthèse « ouvrir le colis » retirée pour tenir sous 900)" if trimmed else "")))

# --- KB 0004 : une phrase ajoutée ---
k4 = kb["04"]
t4 = k4["text"].replace("\r\n", "\n")
A4 = "puis le livreur vous appelle avant d'arriver."
if t4.count(A4) != 1:
    die("fiche 0004 : ancre introuvable")
n4 = t4.replace(A4, A4 + nb(" Vous pouvez ouvrir le colis et vérifier vos produits devant lui ; si un produit est abîmé, défectueux ou n'est pas le bon, dites-le-lui tout de suite."))
if len(n4) > 900:
    die(f"fiche 0004 : {len(n4)} caractères > 900")
plan.append(("kb", "id=eq." + k4["id"], {"text": n4}, f"fiche 0004 : {len(t4)}c -> {len(n4)}c"))

# --- Pages ---
now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
for (slug, loc), row in pages.items():
    body_md = row["body_md"]
    crlf = "\r\n" in body_md
    s = body_md.replace("\r\n", "\n")
    T = FR if loc == "fr" else EN
    edits = [e for e in page_edits(loc, T)]
    # sélection des remplacements propres à la page
    if slug == "cgv":
        edits = [edits[0]]  # art. 8 seulement
    else:
        edits = edits[1:]  # jour de la livraison + conditions/section
    for old, new in edits:
        if slug == "cgv" and loc == "fr":
            new = new + "\n\n" + DATE_FR
        if slug == "cgv" and loc == "en":
            new = new + "\n\n" + DATE_EN
        if s.count(old) != 1:
            pat = re.compile("".join("[ \u00a0\u202f]" if c in " \u00a0\u202f" else re.escape(c) for c in old))
            found = pat.findall(s)
            if len(found) != 1:
                die(f"page {slug}/{loc} : ancre introuvable ou multiple : {old[:60]!r}")
            old = found[0]
        s = s.replace(old, new, 1)
    if crlf:
        s = s.replace("\n", "\r\n")
    plan.append(("pages", f"slug=eq.{slug}&locale=eq.{loc}", {"body_md": s, "updated_at": now}, f"page {slug}/{loc} : {len(body_md)}c -> {len(s)}c"))

for t, q, patch, label in plan:
    print(("ÉCRIT   " if APPLY else "à blanc ") + label)
if not APPLY:
    sys.exit(0)
for t, q, patch, label in plan:
    res = call("PATCH", f"{t}?{q}", patch, prefer="return=representation")
    if not res or len(res) != 1:
        die(f"écriture inattendue pour {label} : {len(res or [])} ligne(s)")
print("terminé :", len(plan), "écritures")
