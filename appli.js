"use strict";
/* Les textes viennent de donnees/*.json et sont toujours insérés comme du texte, jamais comme du HTML. */
(() => {
  const NB = "\u00a0";
  const contenu = document.getElementById("contenu");
  const cacheMois = new Map();
  let index = null, requete = "", rendu = 0;

  function el(nom, props, ...enfants) {
    const n = document.createElement(nom);
    for (const [cle, val] of Object.entries(props || {})) {
      if (val === null || val === undefined || val === false) continue;
      if (cle.startsWith("on")) n.addEventListener(cle.slice(2), val);
      else n.setAttribute(cle, val);
    }
    n.append(...enfants.flat().filter(e => e !== null && e !== undefined && e !== false));
    return n;
  }
  const versDate = iso => { const [a, m, j] = iso.split("-").map(Number); return new Date(a, m - 1, j, 12); };
  const ecrire = (iso, options) => versDate(iso).toLocaleDateString("fr-FR", options).replace(/\b1 (?=[a-zéû])/, "1er ");
  const majuscule = t => t.charAt(0).toUpperCase() + t.slice(1);
  const dateLongue = iso => majuscule(ecrire(iso, { weekday: "long", day: "numeric", month: "long" }));
  const dateCourte = iso => ecrire(iso, { day: "numeric", month: "long" });
  const nomMois = m => majuscule(ecrire(m + "-01", { month: "long", year: "numeric" }).replace("1er ", ""));
  const simplifier = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const lienSur = u => { try { return new URL(u).protocol === "https:" ? u : null; } catch { return null; } };
  const rubrique = id => index.rubriques.find(r => r.id === id);
  const joursDe = type => Object.keys(index.jours).filter(j => index.jours[j].includes(type)).sort();

  async function lire(chemin) {
    const rep = await fetch(chemin, { cache: "no-cache" });
    if (!rep.ok) throw new Error(`${chemin} : ${rep.status}`);
    return rep.json();
  }
  function chargerMois(m) {
    if (!cacheMois.has(m)) {
      const p = lire(`donnees/${m}.json`).then(d => d.editions);
      p.catch(() => cacheMois.delete(m));
      cacheMois.set(m, p);
    }
    return cacheMois.get(m);
  }

  function vueSujet(ed, s, niveau, avecDate) {
    const url = lienSur(s.source.url);
    return el("li", { class: "sujet" },
      el(niveau, {}, s.titre),
      el("p", {}, s.resume),
      s.pratique ? el("p", {}, el("strong", {}, `${rubrique(ed.type).pratique}${NB}: `), s.pratique) : null,
      el("p", { class: "source" },
        s.confirme === false ? "Non confirmé. " : null,
        url ? el("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, s.source.nom) : s.source.nom,
        `, ${dateCourte(s.source.date)}`,
        avecDate ? [". Paru dans ", el("a", { href: `#/${ed.type}/${ed.date}` }, `${rubrique(ed.type).nom.toLowerCase()} du ${dateCourte(ed.date)}`)] : null));
  }

  async function pageEdition(type, demande) {
    const r = rubrique(type), jours = joursDe(type);
    if (!jours.length) return [el("h1", {}, r.nom), el("p", { class: "discret" }, `Première parution bientôt${NB}: ${r.quand}.`)];
    const jour = demande || jours.at(-1), rang = jours.indexOf(jour);
    if (rang < 0) return [el("h1", {}, "Rien ce jour-là"),
      el("p", { class: "discret" }, el("a", { href: `#/${type}` }, "Voir la dernière parution"))];
    const ed = (await chargerMois(jour.slice(0, 7))).find(e => e.date === jour && e.type === type);
    const page = [el("h1", {}, dateLongue(jour))];
    if (ed.note) page.push(el("p", { class: "discret" }, ed.note));
    if (r.grouper) {
      for (const t of r.themes) {
        const du = ed.sujets.filter(s => s.theme === t.id);
        if (du.length) page.push(el("h2", {}, t.nom), el("ul", {}, du.map(s => vueSujet(ed, s, "h3"))));
      }
    } else page.push(el("ul", {}, ed.sujets.map(s => vueSujet(ed, s, "h2"))));
    const avant = jours[rang - 1], apres = jours[rang + 1];
    if (avant || apres) page.push(el("div", { class: "voisines" },
      avant ? el("a", { href: `#/${type}/${avant}` }, `Précédente${NB}: ${dateCourte(avant)}`) : null,
      apres ? el("a", { class: "suivante", href: `#/${type}/${apres}` }, `Suivante${NB}: ${dateCourte(apres)}`) : null));
    return page;
  }

  function listeJours() {
    if (!index.mois.length) return [el("p", { class: "discret" }, "Aucune parution pour l'instant.")];
    return index.mois.flatMap(m => [
      el("h2", {}, nomMois(m)),
      el("ul", { class: "jours" }, Object.keys(index.jours).filter(j => j.startsWith(m)).sort().reverse()
        .flatMap(j => index.rubriques.filter(r => index.jours[j].includes(r.id)).map(r =>
          el("li", {}, el("a", { href: `#/${r.id}/${j}` }, `${dateLongue(j)}${r.id === index.rubriques[0].id ? "" : `, ${r.nom.toLowerCase()}`}`)))))]);
  }
  async function pageArchives() {
    const zone = el("div", { "aria-live": "polite" });
    let tour = 0;
    async function chercher() {
      const mien = ++tour, mots = simplifier(requete).split(/\s+/).filter(Boolean);
      if (!mots.length) { zone.replaceChildren(...listeJours()); return; }
      let eds;
      try { eds = (await Promise.all(index.mois.map(chargerMois))).flat(); }
      catch { zone.replaceChildren(el("p", { class: "discret" }, "Les archives n'ont pas pu être lues. Vérifie ta connexion, puis relance la recherche.")); return; }
      if (mien !== tour) return;
      const trouves = eds.flatMap(e => e.sujets.filter(s => {
        const texte = simplifier([s.titre, s.resume, s.pratique, s.source.nom].join(" "));
        return mots.every(m => texte.includes(m));
      }).map(s => [e, s]));
      zone.replaceChildren(
        el("p", { class: "discret" }, trouves.length ? `${trouves.length} news trouvée${trouves.length > 1 ? "s" : ""}` : `Aucune news ne contient «${NB}${requete.trim()}${NB}». Essaie avec moins de mots.`),
        el("ul", {}, trouves.slice(0, 100).map(([e, s]) => vueSujet(e, s, "h2", true))));
    }
    await chercher();
    return [el("h1", {}, "Archives"),
      el("div", { class: "recherche" },
        el("label", { for: "q" }, "Rechercher une news"),
        el("input", { id: "q", type: "search", autocomplete: "off", value: requete, oninput: e => { requete = e.target.value; chercher(); } })),
      zone];
  }

  function menu(actif) {
    document.getElementById("menu").replaceChildren(
      ...[...index.rubriques.map(r => [r.id, r.menu || r.nom]), ["archives", "Archives"]].map(([id, nom]) =>
        el("a", { href: `#/${id}`, "aria-current": id === actif ? "page" : null }, nom)));
  }
  async function afficher(haut = true) {
    const mien = ++rendu;
    const [voulue, jour] = location.hash.replace(/^#\/?/, "").split("/");
    let page, actif = null;
    try {
      if (!index) index = await lire("donnees/index.json");
      if (voulue === "archives") { actif = "archives"; page = await pageArchives(); }
      else { actif = (rubrique(voulue) || index.rubriques[0]).id; page = await pageEdition(actif, jour); }
    } catch (err) {
      console.error(err);
      page = [el("h1", {}, "Les news n'ont pas pu être chargées"),
        el("p", { class: "discret" }, "Vérifie ta connexion, puis recharge la page."),
        el("button", { type: "button", onclick: () => location.reload() }, "Recharger la page")];
    }
    if (mien !== rendu) return;
    if (index) menu(actif);
    contenu.replaceChildren(...page);
    if (haut) scrollTo(0, 0);
  }
  addEventListener("hashchange", () => afficher());
  // De retour sur la page plus tard : on relit les news publiées entre-temps.
  let vu = Date.now();
  document.addEventListener("visibilitychange", () => {
    if (document.hidden || Date.now() - vu < 10 * 60e3) return;
    vu = Date.now(); index = null; cacheMois.clear(); afficher(false);
  });
  afficher();
})();
