// Lecture seule : état actuel des fiches KB 0003/0013 et des pages livraison-retours / cgv. N'affiche aucun secret.
import { readFileSync, writeFileSync } from "node:fs";

const env = Object.fromEntries(
  readFileSync(process.argv[2], "utf8")
    .split(/\r?\n/)
    .filter((l) => l && !l.startsWith("#") && l.includes("="))
    .map((l) => [l.slice(0, l.indexOf("=")).trim(), l.slice(l.indexOf("=") + 1).trim().replace(/^["']|["']$/g, "")]),
);
const url = env.NEXT_PUBLIC_SUPABASE_URL;
const key = env.SUPABASE_SERVICE_ROLE_KEY;
if (!url || !key) throw new Error("variables manquantes");

async function get(path) {
  const r = await fetch(`${url}/rest/v1/${path}`, { headers: { apikey: key, Authorization: `Bearer ${key}` } });
  if (!r.ok) throw new Error(`${path} -> ${r.status}`);
  return r.json();
}

const kb = await get("kb?id=in.(5eed0000-0000-4000-8000-000000000003,5eed0000-0000-4000-8000-000000000013)&select=id,tag,title,text,keywords,active,status,source,updated_at");
const pages = await get("pages?slug=in.(livraison-retours,cgv)&select=slug,locale,title,body_md,updated_at");
writeFileSync(process.argv[3], JSON.stringify({ at: new Date().toISOString(), kb, pages }, null, 2), "utf8");
console.log("kb:", kb.map((k) => `${k.id.slice(-2)} ${k.title} [${k.status}/${k.active}] ${k.text.length}c`).join(" | "));
console.log("pages:", pages.map((p) => `${p.slug}/${p.locale} ${p.body_md.length}c maj=${p.updated_at}`).join(" | "));
