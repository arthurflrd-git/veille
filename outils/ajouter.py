#!/usr/bin/env python3
"""Ajoute une édition au site de veille, après l'avoir vérifiée.

Usage : python3 outils/ajouter.py edition.json

Format attendu :
{
  "type": "veille",                 # ou "securite" (voir "rubriques" dans donnees/index.json)
  "date": "2026-12-29",
  "note": "",                       # facultatif, ex. « Peu d'actualité aujourd'hui. »
  "sujets": [
    {
      "theme": "windows",           # un thème de la rubrique
      "dessin": "/tmp/1.svg",       # l'illustration faite pour cette news avec outils/dessin.py
      "titre": "...",
      "resume": "...",
      "pratique": "...",            # « Pour le magasin » ou « Quoi faire »
      "confirme": true,
      "source": {"nom": "CERT-FR", "url": "https://...", "date": "2026-12-28"}
    }
  ]
}

Chaque news doit avoir son propre dessin : voir le mode d'emploi en tête de outils/dessin.py.
Il est rangé dans images/news/. Sans « dessin », c'est l'image actuelle de la news qui reste, ou
à défaut un dessin général du thème.

Relancer le script avec la même date et le même type remplace l'édition.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

DONNEES = Path(__file__).resolve().parent.parent / "donnees"
IMAGES = DONNEES.parent / "images"
TAILLE_DESSIN = 40_000
LIMITES = {"titre": 90, "resume": 380, "pratique": 220, "note": 300}


def jour(texte, champ, erreurs):
    try:
        d = date.fromisoformat(texte)
        if d.isoformat() == texte:
            return d
    except (TypeError, ValueError):
        pass
    erreurs.append(f"{champ} : date invalide {texte!r} (attendu AAAA-MM-JJ)")
    return None


def texte(obj, champ, ou, erreurs, obligatoire=True):
    v = obj.get(champ) or ""
    if not isinstance(v, str):
        erreurs.append(f"{ou}{champ} : du texte est attendu")
        return ""
    v = " ".join(v.split())
    if obligatoire and not v:
        erreurs.append(f"{ou}{champ} : manquant")
    if len(v) > LIMITES.get(champ, 200):
        erreurs.append(f"{ou}{champ} : {len(v)} caractères, maximum {LIMITES.get(champ, 200)}")
    return v


def lire_dessin(chemin, ou, erreurs):
    """Un dessin est un SVG de 640 x 360 fait de formes simples, sans script, image ni lien externe."""
    try:
        svg = Path(chemin).read_text(encoding="utf-8")
        racine = ElementTree.fromstring(svg)
    except (OSError, UnicodeDecodeError, ElementTree.ParseError) as e:
        erreurs.append(f"{ou}dessin : illisible ({e})")
        return None
    permis = {"svg", "g", "rect", "circle", "path", "text"}
    balises = {n.tag.rsplit("}", 1)[-1] for n in racine.iter()}
    if racine.get("viewBox") != "0 0 640 360":
        erreurs.append(f"{ou}dessin : viewBox « 0 0 640 360 » attendu")
    if balises - permis or "<!" in svg or "<?" in svg or re.search(r"\son\w+=|href|url\(|style=", svg):
        erreurs.append(f"{ou}dessin : seules les formes de outils/dessin.py sont permises")
    if len(svg) > TAILLE_DESSIN:
        erreurs.append(f"{ou}dessin : {len(svg)} caractères, maximum {TAILLE_DESSIN}")
    return svg


def verifier(ed, index, actuelles):
    erreurs, dessins = [], {}
    rub = next((r for r in index["rubriques"] if r["id"] == ed.get("type")), None)
    if rub is None:
        return None, dessins, [f"type inconnu : {ed.get('type')!r}"]
    d = jour(ed.get("date"), "date", erreurs)
    themes = {t["id"] for t in rub["themes"]}
    sujets = ed.get("sujets")
    if not isinstance(sujets, list):
        return None, dessins, erreurs + ["sujets : une liste est attendue"]
    propre = {
        "id": f"{ed.get('date')}-{rub['id']}",
        "type": rub["id"],
        "date": ed.get("date"),
        "note": texte(ed, "note", "", erreurs, False),
        "sujets": [],
    }
    if not sujets and not propre["note"]:
        erreurs.append("aucun sujet : explique pourquoi dans « note »")
    if len(sujets) > rub["maximum"]:
        erreurs.append(f"{len(sujets)} sujets, maximum {rub['maximum']}")
    for n, s in enumerate(sujets, 1):
        ou = f"sujet {n}, "
        if s.get("theme") not in themes:
            erreurs.append(f"{ou}theme : {s.get('theme')!r} n'est pas dans {sorted(themes)}")
        ident = f"{propre['id']}-{n}"
        if s.get("dessin"):
            dessins[ident] = lire_dessin(s["dessin"], ou, erreurs)
            img = f"news/{ident}"
        else:
            img = actuelles.get(ident, "")
        src = s.get("source") or {}
        url = src.get("url") or ""
        morceaux = urlsplit(url) if isinstance(url, str) else urlsplit("")
        if morceaux.scheme != "https" or not morceaux.hostname:
            erreurs.append(f"{ou}source.url : adresse https attendue, reçu {url!r}")
        sd = jour(src.get("date"), f"{ou}source.date", erreurs)
        if d and sd and sd > d:
            erreurs.append(f"{ou}source.date : postérieure à l'édition")
        propre["sujets"].append({
            "id": ident,
            "theme": s.get("theme"),
            "image": img,
            "titre": texte(s, "titre", ou, erreurs),
            "resume": texte(s, "resume", ou, erreurs),
            "pratique": texte(s, "pratique", ou, erreurs, False),
            "confirme": s.get("confirme", True) is not False,
            "source": {"nom": texte(src, "nom", ou + "source.", erreurs), "url": url, "date": src.get("date")},
        })
    return propre, dessins, erreurs


def ecrire(chemin, contenu):
    tmp = chemin.with_suffix(".tmp")
    tmp.write_text(json.dumps(contenu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(chemin)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    index = json.loads((DONNEES / "index.json").read_text(encoding="utf-8"))
    ed = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    mois = str(ed.get("date"))[:7]
    fichier = DONNEES / f"{mois}.json"
    contenu = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {"mois": mois, "editions": []}
    actuelles = {x["id"]: x.get("image", "") for e in contenu["editions"] for x in e["sujets"]}
    ed, dessins, erreurs = verifier(ed, index, actuelles)
    if erreurs:
        sys.exit("Édition refusée :\n- " + "\n- ".join(erreurs))
    (IMAGES / "news").mkdir(parents=True, exist_ok=True)
    for ident, svg in dessins.items():
        (IMAGES / "news" / f"{ident}.svg").write_text(svg, encoding="utf-8")
    remplace = any(e["id"] == ed["id"] for e in contenu["editions"])
    contenu["editions"] = sorted([e for e in contenu["editions"] if e["id"] != ed["id"]] + [ed],
                                 key=lambda e: (e["date"], e["type"]), reverse=True)
    ecrire(fichier, contenu)
    index["mois"] = sorted(set(index["mois"]) | {mois}, reverse=True)
    index["jours"][ed["date"]] = sorted(set(index["jours"].get(ed["date"], [])) | {ed["type"]})
    index["jours"] = dict(sorted(index["jours"].items(), reverse=True))
    ecrire(DONNEES / "index.json", index)
    print(f"{'Remplacée' if remplace else 'Ajoutée'} : {ed['id']} ({len(ed['sujets'])} sujets, {len(dessins)} dessins)")


if __name__ == "__main__":
    main()
