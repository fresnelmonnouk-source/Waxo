"""Applique les 4 textes « livraison offerte » validés (2026-10-15) en base. `--apply` pour écrire ; sinon passage à blanc.
Garde-fous : chaque texte actuel doit être celui attendu (graine d'origine) ; sinon arrêt sans rien écrire. N'affiche aucun secret."""
import io, json, sys, urllib.request, datetime, re

env_path, backup_path, mode = sys.argv[1], sys.argv[2], sys.argv[3]
APPLY = mode == "--apply"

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


def nb(t):
    return t.replace("« ", "« ").replace(" »", " »").replace(" :", " :").replace(" ;", " ;")


# ---------- textes validés ----------
KB3 = nb("À Cotonou et Abomey-Calavi, la livraison coûte 1 000 F et elle est offerte dès 15 000 F d'achat, ou quand tous les articles du panier portent la mention « livraison offerte ». Dans les autres villes du Bénin, elle coûte 2 500 F : la livraison offerte ne concerne que la zone Cotonou et Calavi. Pour savoir si un article ou un pack porte la mention, regardez sa fiche ou votre panier. Si un seul article du panier ne la porte pas, le tarif habituel s'applique. Il n'y a qu'un seul frais de livraison par commande, quel que soit le nombre d'articles. Un pack a sa propre mention : elle ne s'applique pas à ses produits achetés séparément, et celle d'un produit ne s'applique pas au pack. Les frais de livraison s'ajoutent au prix des produits et vous voyez le total avant de valider votre commande. Les prix sont en francs CFA, toutes taxes comprises.")
KB3_OLD_START = "À Cotonou et Abomey-Calavi, la livraison coûte 1 000 F et elle est offerte dès 15 000 F d'achat."
KB3_KEYWORDS_ADD = " article articles panier pack mention un seul frais"
KB13_OLD = "Vous commandez le pack en un clic, nous emballons tout ensemble et nous livrons un seul colis. Si un des produits"
KB13_NEW = nb("Vous commandez le pack en un clic, nous emballons tout ensemble et nous livrons un seul colis. Un pack peut porter la mention « livraison offerte » à Cotonou et Calavi : si c'est le cas, elle est indiquée sur la page du pack. Si un des produits")

FR_P1 = "Un article ou un pack peut porter la mention « livraison offerte ». Vous la voyez sur sa fiche et dans votre panier."
FR_P2 = "À Cotonou et Calavi, la livraison est offerte quand tous les articles de votre panier portent cette mention. Si un seul article ne la porte pas, le tarif habituel s'applique : {{shipping.cotonou}}, offerte dès {{shipping.freeFrom}} d'achat. Il n'y a qu'un seul frais de livraison par commande, quel que soit le nombre d'articles."
FR_P3 = "Un pack a sa propre mention : elle ne s'applique pas aux produits du pack achetés séparément, et la mention d'un produit ne s'applique pas au pack. Hors de Cotonou et Calavi, cette mention ne change rien : le tarif habituel s'applique ({{shipping.autre}}). Le total, livraison comprise, s'affiche toujours avant que vous validiez votre commande."
EN_P1 = "An item or a pack can carry the “free delivery” mention. You can see it on its page and in your cart."
EN_P2 = "In Cotonou and Calavi, delivery is free when every item in your cart carries this mention. If a single item does not, the usual fee applies: {{shipping.cotonou}}, free from {{shipping.freeFrom}} of purchases. There is only one delivery fee per order, however many items it contains."
EN_P3 = "A pack has its own mention: it does not apply to the products of the pack bought separately, and a product's mention does not apply to the pack. Outside Cotonou and Calavi, this mention changes nothing: the usual fee applies ({{shipping.autre}}). The total, delivery included, is always shown before you confirm your order."

PAGE_EDITS = {
    ("livraison-retours", "fr"): [
        ("| {{shipping.cotonou}}, offerte dès {{shipping.freeFrom}} |\n| Autres villes du Bénin",
         nb("| {{shipping.cotonou}}, offerte dès {{shipping.freeFrom}} d'achat, ou si tous les articles du panier sont à livraison offerte (voir ci-dessous) |\n| Autres villes du Bénin")),
        ("## Le jour de la livraison\n",
         nb("## Livraison offerte à Cotonou et Calavi\n\n" + FR_P1 + "\n\n" + FR_P2 + "\n\n" + FR_P3 + "\n\n## Le jour de la livraison\n")),
    ],
    ("livraison-retours", "en"): [
        ("| {{shipping.cotonou}}, free from {{shipping.freeFrom}} |\n| Other cities in Benin",
         "| {{shipping.cotonou}}, free from {{shipping.freeFrom}} of purchases, or if every item in your cart is marked free delivery (see below) |\n| Other cities in Benin"),
        ("## On delivery day\n",
         "## Free delivery in Cotonou and Calavi\n\n" + EN_P1 + "\n\n" + EN_P2 + "\n\n" + EN_P3 + "\n\n## On delivery day\n"),
    ],
    ("cgv", "fr"): [
        ("La livraison coûte {{shipping.cotonou}} et elle est offerte dès {{shipping.freeFrom}} d'achat.",
         nb("La livraison coûte {{shipping.cotonou}} et elle est offerte dès {{shipping.freeFrom}} d'achat. Elle est aussi offerte lorsque tous les articles de votre commande portent la mention « livraison offerte », affichée sur leur fiche et dans votre panier. Si un seul article ne porte pas cette mention, le tarif habituel s'applique. Un seul frais de livraison est compté par commande, quel que soit le nombre d'articles. La mention d'un pack s'applique au pack, et non aux produits qu'il contient lorsqu'ils sont achetés séparément. Cette mention ne concerne que Cotonou et Calavi.")),
    ],
    ("cgv", "en"): [
        ("Delivery costs {{shipping.cotonou}} and is free from {{shipping.freeFrom}} of purchases.",
         "Delivery costs {{shipping.cotonou}} and is free from {{shipping.freeFrom}} of purchases. It is also free when every item in your order carries the “free delivery” mention, shown on the item page and in your cart. If a single item does not carry this mention, the usual fee applies. One delivery fee is charged per order, however many items it contains. A pack's mention applies to the pack, not to the products it contains when they are bought separately. This mention only applies in Cotonou and Calavi."),
    ],
}


def die(msg):
    print("ARRÊT :", msg)
    sys.exit(2)


# ---------- lecture + sauvegarde ----------
KBIDS = "(5eed0000-0000-4000-8000-000000000003,5eed0000-0000-4000-8000-000000000013)"
kb = {r["id"][-2:]: r for r in call("GET", f"kb?id=in.{KBIDS}&select=id,tag,title,text,keywords,active,status,source,updated_at")}
pages = {(r["slug"], r["locale"]): r for r in call("GET", "pages?slug=in.(livraison-retours,cgv)&select=slug,locale,title,body_md,updated_at")}
if set(kb) != {"03", "13"} or len(pages) != 4:
    die("lignes attendues introuvables")
io.open(backup_path, "w", encoding="utf-8").write(json.dumps({"at": datetime.datetime.utcnow().isoformat() + "Z", "kb": list(kb.values()), "pages": [pages[k] for k in pages]}, ensure_ascii=False, indent=2))

plan = []
# KB 0003 : texte actuel = graine d'origine (jamais édité)
k3 = kb["03"]
t3 = k3["text"].replace("\r\n", "\n")
if not t3.startswith(KB3_OLD_START) or len(t3) > 600:
    die("fiche 0003 : texte actuel différent de la graine d'origine")
if len(KB3) > 900:
    die("fiche 0003 : nouveau texte > 900")
kw3 = k3["keywords"] if KB3_KEYWORDS_ADD.strip() in k3["keywords"] else k3["keywords"].rstrip() + KB3_KEYWORDS_ADD
plan.append(("kb", "id=eq." + k3["id"], {"text": KB3, "keywords": kw3}, f"fiche 0003 : {len(t3)}c -> {len(KB3)}c"))
# KB 0013 : insertion d'une phrase
k13 = kb["13"]
t13 = k13["text"].replace("\r\n", "\n")
if t13.count(KB13_OLD) != 1:
    die("fiche 0013 : ancre introuvable")
n13 = t13.replace(KB13_OLD, KB13_NEW)
if len(n13) > 900:
    die("fiche 0013 : > 900")
plan.append(("kb", "id=eq." + k13["id"], {"text": n13}, f"fiche 0013 : {len(t13)}c -> {len(n13)}c"))
# Pages
now = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "+00:00"
for key, edits in PAGE_EDITS.items():
    row = pages[key]
    body = row["body_md"]
    crlf = "\r\n" in body
    s = body.replace("\r\n", "\n")
    for old, new in edits:
        if s.count(old) != 1:
            die(f"page {key} : ancre introuvable ou multiple : {old[:60]!r}")
        s = s.replace(old, new, 1)
    if crlf:
        s = s.replace("\n", "\r\n")
    plan.append(("pages", f"slug=eq.{key[0]}&locale=eq.{key[1]}", {"body_md": s, "updated_at": now}, f"page {key[0]}/{key[1]} : {len(body)}c -> {len(s)}c (CRLF={crlf})"))

for t, q, patch, label in plan:
    print(("ÉCRIT  " if APPLY else "à blanc ") + label)
if not APPLY:
    sys.exit(0)
for t, q, patch, label in plan:
    res = call("PATCH", f"{t}?{q}", patch, prefer="return=representation")
    if not res or len(res) != 1:
        die(f"écriture inattendue pour {label} : {len(res or [])} ligne(s)")
print("terminé :", len(plan), "écritures")
