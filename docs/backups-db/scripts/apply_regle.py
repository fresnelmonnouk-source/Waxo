"""Textes « défaut ou erreur : qui paie » validés par Fresnel (2026-10-17) : partie CODE (replis, assistant, defaults + seed 0005).
La date d'entrée en vigueur n'est PAS dans le code : elle est ajoutée seulement à la version en base, le jour de la publication."""
import io, os, sys

root = sys.argv[1]


def rd(rel):
    s = io.open(os.path.join(root, rel), encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    return s.replace("\r\n", "\n"), nl


def wr(rel, s, nl):
    io.open(os.path.join(root, rel), "w", encoding="utf-8", newline="").write(s.replace("\n", nl))


def nb(t):
    return t.replace("« ", "« ").replace(" »", " »").replace(" :", " :").replace(" ;", " ;").replace(" ?", " ?").replace(" !", " !")


def rep(s, old, new, label):
    # Le texte existant peut déjà porter des espaces insécables (messages) ou des espaces simples (defaults.ts) : on accepte les deux.
    if s.count(old) != 1 and s.count(nb(old)) == 1:
        old = nb(old)
    if s.count(old) != 1:
        import re
        pat = re.compile("".join("[   ]" if c in "   " else re.escape(c) for c in old))
        found = pat.findall(s)
        assert len(found) == 1, "%s : %d occurrence(s) de %r" % (label, len(found), old[:70])
        old = found[0]
    assert s.count(old) == 1, "%s : %d occurrence(s) de %r" % (label, s.count(old), old[:70])
    return s.replace(old, new, 1)


# ---------------- textes ----------------
FR = dict(
    p1="À la réception, vous pouvez ouvrir le colis et vérifier vos produits devant le livreur. Si un produit est abîmé, défectueux ou ne correspond pas à votre commande, dites-le au livreur avant qu'il ne parte. Il reprend le produit et nous l'échangeons ou nous vous remboursons, frais de livraison payés compris. Écrivez-nous aussi sur WhatsApp le jour même, avec une photo si possible.",
    p2="Si vous vous en apercevez seulement après le départ du livreur, signalez-le dans les 48 h qui suivent la réception, avec une photo et votre numéro de commande. Nous échangeons le produit ou nous vous remboursons son prix, mais les frais de retour et de livraison restent à votre charge.",
    p3="Un défaut qui n'apparaît qu'à l'usage peut aussi nous être signalé, dès que vous le constatez, avec une photo ou une vidéo. L'équipe examine votre demande ; les frais de retour et de livraison restent à votre charge.",
    p4="Nous vérifions chaque produit avant de l'expédier. Un défaut causé par le client (chute, choc, mauvaise utilisation, contact avec l'eau ou un liquide, produit ouvert, démonté ou modifié) n'est pas pris en charge : il ne donne droit ni à un échange ni à un remboursement. Pour traiter une demande, nous pouvons demander une photo ou une vidéo et examiner le produit.",
    p5="Ces règles ne limitent pas les droits que la loi vous reconnaît.",
    day="Vous pouvez ouvrir le colis et vérifier vos produits devant le livreur. Si un produit est abîmé, défectueux ou n'est pas le bon, dites-le-lui avant qu'il ne parte. Écrivez-nous aussi sur WhatsApp le jour même, avec une photo si possible. Voir « Un défaut ou une erreur ? » plus bas.",
    defH="Un défaut ou une erreur ?",
    d1="Remarqué devant le livreur : nous reprenons le produit et nous l'échangeons ou nous vous remboursons, frais de livraison payés compris.",
    d2="Découvert après le départ du livreur : écrivez-nous dans les 48 h qui suivent la réception, avec une photo et votre numéro de commande. Nous échangeons le produit ou nous vous remboursons son prix, mais les frais de retour et de livraison restent à votre charge.",
    d3="Défaut qui n'apparaît qu'à l'usage : écrivez-nous dès que vous le constatez, avec une photo ou une vidéo. L'équipe examine votre demande ; les frais de retour et de livraison restent à votre charge.",
    d4="Nous vérifions chaque produit avant de l'expédier. Un défaut causé par le client (chute, choc, mauvaise utilisation, contact avec l'eau ou un liquide, produit ouvert, démonté ou modifié) n'est pas pris en charge : il ne donne droit ni à un échange ni à un remboursement.",
    cond="Le produit doit être non utilisé, complet et dans son emballage d'origine. Les produits d'hygiène ne sont plus repris une fois descellés, sauf s'ils ont un défaut. Pour un simple changement d'avis hors de Cotonou et Calavi, les frais de retour sont à votre charge.",
    condShort="Produit non utilisé, complet et dans son emballage d'origine. Les produits d'hygiène descellés sont exclus, sauf défaut. Pour un simple changement d'avis hors de Cotonou et Calavi, les frais de retour sont à votre charge.",
    s7="Pour un simple changement d'avis hors de Cotonou et Calavi, les frais de retour sont à la charge du client. ",
    s8="À la réception, le client peut ouvrir le colis devant le livreur. Un produit abîmé, défectueux ou erroné signalé au livreur à la remise est repris, et Wá xɔ l'échange ou le rembourse, frais de livraison payés compris ; le client le confirme aussi sur WhatsApp le jour même. Si le défaut ou l'erreur n'est constaté qu'après le départ du livreur, il est à signaler dans les 48 h suivant la réception, photo à l'appui : Wá xɔ échange le produit ou en rembourse le prix, mais les frais de retour et de livraison restent à la charge du client. Un défaut qui n'apparaît qu'à l'usage peut aussi être signalé dès sa découverte ; l'équipe examine la demande et les frais de retour et de livraison restent à la charge du client. Wá xɔ vérifie chaque produit avant de l'expédier ; un défaut causé par le client (chute, choc, mauvaise utilisation, contact avec un liquide, produit ouvert, démonté ou modifié) n'est pas pris en charge. Ces règles ne limitent pas les droits que la loi reconnaît au client.",
    returns_old="Hors de Cotonou et Calavi, le renvoi est à votre charge pour un simple changement d'avis ; il est à nos frais en cas de défaut ou d'erreur de notre part.",
    returns_new="Hors de Cotonou et Calavi, le renvoi est à votre charge pour un simple changement d'avis. En cas de défaut ou d'erreur, dites-le au livreur à la remise : le produit est repris et les frais de livraison payés sont remboursés. Si vous le découvrez après, signalez-le sous 48 h avec une photo : les frais de retour et de livraison restent à votre charge. Nous vérifions chaque produit avant l'envoi. Un défaut causé par le client (chute, choc, liquide, mauvaise utilisation) n'est ni échangé ni remboursé.",
)
EN = dict(
    p1="When you receive your order, you can open the parcel and check your products in front of the courier. If a product is damaged, faulty or does not match your order, tell the courier before they leave. The courier takes the product back and we exchange it or refund you, delivery fees you paid included. Please also write to us on WhatsApp the same day, with a photo if possible.",
    p2="If you only notice it after the courier has left, report it within 48 hours of receipt, with a photo and your order number. We exchange the product or refund its price, but the return and delivery fees remain at your charge.",
    p3="A defect that only appears with use can also be reported to us, as soon as you notice it, with a photo or a video. The team will look at your request; the return and delivery fees remain at your charge.",
    p4="We check every product before shipping it. A defect caused by the customer (drop, impact, misuse, contact with water or liquid, opened, dismantled or modified product) is not covered: it gives no right to an exchange or a refund. To handle a request, we may ask for a photo or a video and examine the product.",
    p5="These rules do not limit the rights the law gives you.",
    day="You can open the parcel and check your products in front of the courier. If a product is damaged, faulty or is not the right one, tell the courier before they leave. Please also write to us on WhatsApp the same day, with a photo if possible. See “A defect or a mistake?” below.",
    defH="A defect or a mistake?",
    d1="Noticed in front of the courier: we take the product back and we exchange it or refund you, delivery fees you paid included.",
    d2="Found after the courier has left: write to us within 48 hours of receipt, with a photo and your order number. We exchange the product or refund its price, but the return and delivery fees remain at your charge.",
    d3="Defect that only appears with use: write to us as soon as you notice it, with a photo or a video. The team will look at your request; the return and delivery fees remain at your charge.",
    d4="We check every product before shipping it. A defect caused by the customer (drop, impact, misuse, contact with water or liquid, opened, dismantled or modified product) is not covered: it gives no right to an exchange or a refund.",
    cond="The product must be unused, complete and in its original packaging. Hygiene products can't be returned once unsealed, unless they're faulty. For a simple change of mind outside Cotonou and Calavi, the return costs are paid by you.",
    condShort="Unused product, complete and in its original packaging. Unsealed hygiene products are excluded, unless faulty. For a simple change of mind outside Cotonou and Calavi, the return costs are paid by you.",
    s7="For a simple change of mind outside Cotonou and Calavi, the return costs are paid by the customer. ",
    s8="On receipt, the customer can open the parcel in front of the courier. A damaged, faulty or wrong product reported to the courier on handover is taken back, and Wá xɔ exchanges or refunds it, delivery fees paid included; the customer also confirms it on WhatsApp the same day. If the defect or error is only noticed after the courier has left, it must be reported within 48 hours of receipt, with a photo: Wá xɔ exchanges the product or refunds its price, but the return and delivery fees remain at the customer's charge. A defect that only appears with use can also be reported as soon as it is discovered; the team examines the request and the return and delivery fees remain at the customer's charge. Wá xɔ checks every product before shipping it; a defect caused by the customer (drop, impact, misuse, contact with a liquid, opened, dismantled or modified product) is not covered. These rules do not limit the rights the law gives the customer.",
    returns_old="Outside Cotonou and Calavi, you pay the return cost for a simple change of mind; we pay it if the product is faulty or the mistake is ours.",
    returns_new="Outside Cotonou and Calavi, you pay the return cost for a simple change of mind. For a defect or a mistake, tell the courier on delivery: the product is taken back and the delivery fees you paid are refunded. If you find it afterwards, report it within 48 hours with a photo: the return and delivery fees remain at your charge. We check every product before shipping it. A defect caused by the customer (drop, impact, liquid, misuse) is neither exchanged nor refunded.",
)

# ---------------- 1. assistant.json : Reply.returns ----------------
for lang, T in (("fr", FR), ("en", EN)):
    f = "src/messages/%s/assistant.json" % lang
    s, nl = rd(f)
    s = rep(s, T["returns_old"], nb(T["returns_new"]) if lang == "fr" else T["returns_new"], f)
    wr(f, s, nl)

# ---------------- 2. account.json : replis ----------------
S7_ANCHOR = {"fr": "La procédure figure sur la page", "en": "The procedure is on"}
for lang, T in (("fr", FR), ("en", EN)):
    n = nb if lang == "fr" else (lambda x: x)
    f = "src/messages/%s/account.json" % lang
    s, nl = rd(f)
    # CGV art. 8 (repli) : remplace tout le texte actuel
    cur8 = {"fr": "Tout défaut ou erreur de produit est à signaler dans les 48 h suivant la réception, photo à l'appui. Wá xɔ échange ou rembourse le produit et prend en charge les frais de retour.",
            "en": "Any defect or product error must be reported within 48 hours of receipt, with a photo. Wá xɔ exchanges or refunds the product and covers the return costs."}[lang]
    s = rep(s, cur8, n(T["s8"]), f + " s8")
    # CGV art. 7 (repli) : phrase manquante sur les frais de retour
    s = rep(s, S7_ANCHOR[lang], n(T["s7"]) + S7_ANCHOR[lang], f + " s7")
    # Page Livraison et retours (repli)
    cond_old = {
        "fr": '"condP": "Produit non utilisé, complet et dans son emballage d\'origine. Les produits d\'hygiène descellés sont exclus, sauf défaut. Le retour est gratuit en cas de défaut ou d\'erreur de notre part. <tbc>[Préciser qui paie le retour pour un changement d\'avis hors de Cotonou.]</tbc>",',
        "en": '"condP": "Unused product, complete and in its original packaging. Unsealed hygiene products are excluded, unless faulty. The return is free in case of a defect or an error on our side. <tbc>[State who pays for the return on a change of mind outside Cotonou.]</tbc>",',
    }[lang]
    new_keys = (
        '"condP": "%s",\n      "defH": "%s",\n      "def1": "%s",\n      "def2": "%s",\n      "def3": "%s",\n      "defCause": "%s",\n      "defLaw": "%s",'
        % (n(T["condShort"]), n(T["defH"]), n(T["d1"]), n(T["d2"]), n(T["d3"]), n(T["d4"]), n(T["p5"]))
    )
    s = rep(s, cond_old, new_keys, f + " condP")
    day_old = {"fr": '"dayP": "Vous recevez une confirmation par WhatsApp avec le créneau de livraison. Le livreur vous appelle avant d\'arriver. {cod}",',
               "en": '"dayP": "You receive a WhatsApp confirmation with the delivery time slot. The courier calls you before arriving. {cod}",'}[lang]
    s = rep(s, day_old, day_old + '\n      "dayCheck": "%s",' % n(T["day"]), f + " dayP")
    wr(f, s, nl)

# ---------------- 3. defaults.ts + seed 0005 (même texte ; apostrophes SQL doublées) ----------------
def page_edits(lang, T):
    n = nb if lang == "fr" else (lambda x: x)
    paras = "\n\n".join(n(T[k]) for k in ("p1", "p2", "p3", "p4", "p5"))
    if lang == "fr":
        art8_old = "Si un produit a un défaut ou ne correspond pas à votre commande, signalez-le dans les 48 h qui suivent la réception, avec une photo. Nous l'échangeons ou nous vous le remboursons, et les frais de retour sont à notre charge."
        cod_anchor = ("{{pay.codShip}}\n\n## Retourner un produit", "{{pay.codShip}}\n\n" + n(T["day"]) + "\n\n## Retourner un produit")
        cond_old = "Le produit doit être non utilisé, complet et dans son emballage d'origine. Les produits d'hygiène ne sont plus repris une fois descellés, sauf s'ils ont un défaut. Si le produit a un défaut ou si l'erreur vient de nous, le retour est gratuit. Pour un simple changement d'avis hors de Cotonou et Calavi, les frais de retour sont à votre charge.\n\n[Écrire au service client]"
        btn = "[Écrire au service client]"
    else:
        art8_old = "If a product is faulty or doesn't match your order, let us know within 48 hours of receipt, with a photo. We exchange it or refund you, and we cover the return costs."
        cod_anchor = ("{{pay.codShip}}\n\n## Returning a product", "{{pay.codShip}}\n\n" + n(T["day"]) + "\n\n## Returning a product")
        cond_old = "The product must be unused, complete and in its original packaging. Hygiene products can't be returned once unsealed, unless they're faulty. If the product is faulty or the mistake is ours, the return is free. For a simple change of mind outside Cotonou and Calavi, the return costs are paid by you.\n\n[Write to customer service]"
        btn = "[Write to customer service]"
    section = "## %s\n\n%s\n\n%s\n\n%s\n\n%s\n\n%s" % (n(T["defH"]), n(T["d1"]), n(T["d2"]), n(T["d3"]), n(T["d4"]), n(T["p5"]))
    cond_new = n(T["cond"]) + "\n\n" + section + "\n\n" + btn
    return [(art8_old, paras), cod_anchor, (cond_old, cond_new)]


for f, sql in (("src/lib/pages/defaults.ts", False), ("supabase/migrations/0005_pages_seed.sql", True)):
    s, nl = rd(f)
    for lang, T in (("fr", FR), ("en", EN)):
        for old, new in page_edits(lang, T):
            if sql:
                old, new = old.replace("'", "''"), new.replace("'", "''")
            s = rep(s, old, new, f + " " + lang)
    wr(f, s, nl)

# ---------------- 4. ShippingDoc.tsx : nouveaux blocs du repli ----------------
f = "src/components/account/legal/ShippingDoc.tsx"
s, nl = rd(f)
s = rep(s, '        <p className="m-0">{t("dayP", values)}</p>\n',
        '        <p className="m-0">{t("dayP", values)}</p>\n        <p className="m-0">{t("dayCheck")}</p>\n', f + " day")
s = rep(s, '        <p className="m-0">{t.rich("condP", richTags)}</p>\n',
        '        <p className="m-0">{t.rich("condP", richTags)}</p>\n\n        <h2 className={DOC_H2}>{t("defH")}</h2>\n        <p className="m-0">{t("def1")}</p>\n        <p className="m-0">{t("def2")}</p>\n        <p className="m-0">{t("def3")}</p>\n        <p className="m-0">{t("defCause")}</p>\n        <p className="m-0">{t("defLaw")}</p>\n', f + " cond")
wr(f, s, nl)
print("ok")
