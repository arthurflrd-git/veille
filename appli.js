"use strict";
/* Les textes viennent de donnees/*.json et sont toujours insérés comme du texte, jamais comme du HTML. */
(() => {
  const NB = "\u00a0";
  const PAR_PAGE = 12;
  const contenu = document.getElementById("contenu");
  const cacheMois = new Map();
  const notes = {};       // phrase d'une édition sans news
  let index = null, requete = "", rendu = 0, montres = PAR_PAGE;

  /* ---------- Outils ---------- */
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
  const dateLongue = iso => ecrire(iso, { day: "numeric", month: "long", year: "numeric" });
  const dateCourte = iso => ecrire(iso, { day: "numeric", month: "long" });
  const simplifier = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const lienSur = u => { try { return new URL(u).protocol === "https:" ? u : null; } catch { return null; } };
  const rubrique = id => index.rubriques.find(r => r.id === id);
  const nomTheme = n => rubrique(n.type).themes.find(t => t.id === n.theme)?.nom || "";
  const image = n => `images/${n.image}.svg`;

  /* ---------- Données ---------- */
  async function lire(chemin) {
    const rep = await fetch(chemin, { cache: "no-cache" });
    if (!rep.ok) throw new Error(`${chemin} : ${rep.status}`);
    return rep.json();
  }
  function chargerMois(m) {
    if (!cacheMois.has(m)) {
      const p = lire(`donnees/${m}.json`).then(d => {
        // Sans image choisie, les deux dessins du thème alternent dans l'ordre de parution.
        const compte = {};
        for (const e of d.editions) notes[`${e.date}-${e.type}`] = e.note;
        return [...d.editions].reverse().map(e => e.sujets.map(s => ({
          ...s, type: e.type, date: e.date,
          image: s.image || `${s.theme}-${(compte[s.theme] = (compte[s.theme] || 0) + 1) % 2 + 1}`
        }))).reverse().flat();
      });
      p.catch(() => cacheMois.delete(m));
      cacheMois.set(m, p);
    }
    return cacheMois.get(m);
  }
  // Remonte les mois jusqu'à avoir assez de news qui conviennent.
  async function chercherNews(garder, combien) {
    const news = [];
    for (const m of index.mois) {
      news.push(...(await chargerMois(m)).filter(garder));
      if (news.length > combien) break;
    }
    return news;
  }

  /* ---------- Cartes ---------- */
  function carte(n, genre) {
    const une = genre === "une", petite = genre === "petite";
    return el(genre === "une" ? "article" : "li", { class: "carte" + (une ? " une" : "") },
      el("img", { src: image(n), alt: "", width: 640, height: 360, loading: une ? null : "lazy" }),
      el("div", { class: "texte" },
        el("p", { class: "theme" }, nomTheme(n)),
        el("h3", {}, el("a", { href: `#/news/${n.id}` }, n.titre)),
        petite ? null : el("p", { class: "extrait" }, n.resume),
        une ? el("p", { class: "lire", "aria-hidden": "true" }, "Lire la news") : null,
        el("p", { class: "meta" }, dateLongue(n.date))));
  }
  const grille = news => el("ul", { class: "grille" }, news.map(n => carte(n)));
  function section(titre, lien, ...corps) {
    return el("section", {}, el("div", { class: "tete" }, el("h2", {}, titre), lien ? el("a", { href: lien }, "Tout voir") : null), corps);
  }

  /* ---------- Pages ---------- */
  async function pageAccueil() {
    if (!index.mois.length) return [el("h1", { class: "page-titre" }, "Les premières news arrivent bientôt"),
      el("p", { class: "discret" }, `Du mardi au samedi en fin d'après-midi pour la veille, le mardi matin pour l'alerte sécurité.`)];
    const veille = await chercherNews(n => n.type === "veille", 6);
    const jourAlerte = Object.keys(index.jours).sort().reverse().find(j => index.jours[j].includes("securite"));
    const alerte = jourAlerte ? (await chargerMois(jourAlerte.slice(0, 7))).filter(n => n.type === "securite" && n.date === jourAlerte) : [];
    const [une, ...suite] = veille.length ? veille : alerte;
    const dernieres = suite.slice(0, 6), vues = new Set([une, ...dernieres]);
    const parOnglet = [];
    for (const o of index.onglets.filter(o => o.id !== "securite")) {
      const news = (await chercherNews(n => n.type === "veille" && o.themes.includes(n.theme) && !vues.has(n), 3)).slice(0, 3);
      if (news.length === 3) parOnglet.push(section(o.nom, `#/${o.id}`, grille(news)));
    }
    return [
      el("h1", { class: "hors-ecran" }, "Veille informatique"),
      une ? section("À la une", null, carte(une, "une")) : null,
      veille.length && dernieres.length ? section("Dernières news", null, grille(dernieres)) : null,
      veille.length && jourAlerte ? section(`Alerte sécurité du ${dateCourte(jourAlerte)}`, "#/securite",
        alerte.length ? el("ul", { class: "liste" }, alerte.map(n => carte(n, "petite")))
          : el("p", { class: "discret" }, notes[`${jourAlerte}-securite`] || "Rien à signaler cette semaine.")) : null,
      ...parOnglet];
  }

  async function pageOnglet(o) {
    const news = await chercherNews(n => o.themes.includes(n.theme), montres);
    return [el("h1", { class: "page-titre" }, o.nom),
      news.length ? grille(news.slice(0, montres)) : el("p", { class: "discret" }, "Aucune news dans cette rubrique pour l'instant."),
      news.length > montres ? el("p", { class: "centre" }, el("button", {
        type: "button", class: "bouton", onclick: () => { montres += PAR_PAGE; afficher(false); }
      }, "Afficher plus de news")) : null];
  }

  async function pageNews(id) {
    const mois = (id || "").slice(0, 7);
    const n = index.mois.includes(mois) ? (await chargerMois(mois)).find(x => x.id === id) : null;
    if (!n) return [el("h1", { class: "page-titre" }, "Cette news n'existe pas"), el("p", {}, el("a", { href: "#/" }, "Retour à l'accueil"))];
    const url = lienSur(n.source.url);
    const autres = (await chercherNews(x => x.theme === n.theme && x.id !== n.id, 3)).slice(0, 3);
    return [
      el("article", { class: "news" },
        el("img", { class: "image", src: image(n), alt: "", width: 640, height: 360 }),
        el("p", { class: "theme" }, nomTheme(n)),
        el("h1", {}, n.titre),
        el("p", { class: "meta" }, dateLongue(n.date), n.confirme === false ? ". Information non confirmée." : null),
        el("p", { class: "corps" }, n.resume),
        n.pratique ? el("div", { class: "magasin" }, el("h2", {}, rubrique(n.type).pratique), el("p", {}, n.pratique)) : null,
        url ? el("a", { class: "bouton", href: url, target: "_blank", rel: "noopener noreferrer" }, `Lire l'article sur ${n.source.nom}`) : null,
        el("p", { class: "meta" }, `Source${NB}: ${n.source.nom}, ${dateLongue(n.source.date)}`)),
      autres.length ? section("Sur le même sujet", null, grille(autres)) : null];
  }

  async function pageArchives() {
    const zone = el("div", { "aria-live": "polite" });
    let tour = 0;
    async function chercher() {
      const mien = ++tour, mots = simplifier(requete).split(/\s+/).filter(Boolean);
      let news;
      try {
        news = await chercherNews(n => {
          const texte = simplifier([n.titre, n.resume, n.pratique, n.source.nom, nomTheme(n)].join(" "));
          return mots.every(m => texte.includes(m));
        }, mots.length ? Infinity : montres);
      } catch {
        zone.replaceChildren(el("p", { class: "discret" }, "Les archives n'ont pas pu être lues. Vérifie ta connexion, puis relance la recherche."));
        return;
      }
      if (mien !== tour) return;
      const phrase = !mots.length ? (news.length ? null : "Aucune news pour l'instant.")
        : news.length ? `${news.length} news trouvée${news.length > 1 ? "s" : ""}`
        : `Aucune news ne contient «${NB}${requete.trim()}${NB}». Essaie avec moins de mots.`;
      zone.replaceChildren(...[phrase ? el("p", { class: "discret" }, phrase) : null, grille(news.slice(0, montres)),
        news.length > montres ? el("p", { class: "centre" }, el("button", { type: "button", class: "bouton", onclick: () => { montres += PAR_PAGE; chercher(); } }, "Afficher plus de news")) : null
      ].filter(Boolean));
    }
    await chercher();
    return [el("h1", { class: "page-titre" }, "Archives"),
      el("div", { class: "recherche" },
        el("label", { for: "q" }, "Rechercher une news"),
        el("input", { id: "q", type: "search", autocomplete: "off", value: requete, oninput: e => { requete = e.target.value; montres = PAR_PAGE; chercher(); } })),
      zone];
  }

  /* ---------- Navigation ---------- */
  function menu(actif) {
    const nav = document.getElementById("menu");
    nav.replaceChildren(...[["", "Accueil"], ...index.onglets.map(o => [o.id, o.nom]), ["archives", "Archives"]].map(([id, nom]) =>
      el("a", { href: `#/${id}`, "aria-current": id === actif ? "page" : null }, nom)));
    const ici = nav.querySelector("[aria-current]");
    if (ici) nav.scrollLeft = ici.offsetLeft - nav.offsetLeft - 60;
    const jours = Object.keys(index.jours).sort();
    document.getElementById("parution").textContent = jours.length ? `Mis à jour le ${dateCourte(jours.at(-1))}` : "";
  }
  async function afficher(haut = true) {
    const mien = ++rendu;
    const [voulue, id] = location.hash.replace(/^#\/?/, "").split("/");
    let page, actif = null;
    try {
      if (!index) index = await lire("donnees/index.json");
      const o = index.onglets.find(x => x.id === voulue);
      if (voulue === "news") page = await pageNews(id);
      else if (voulue === "archives") { actif = "archives"; page = await pageArchives(); }
      else if (o) { actif = o.id; page = await pageOnglet(o); }
      else { actif = ""; page = await pageAccueil(); }
    } catch (err) {
      console.error(err);
      page = [el("h1", { class: "page-titre" }, "Les news n'ont pas pu être chargées"),
        el("p", { class: "discret" }, "Vérifie ta connexion, puis recharge la page."),
        el("button", { type: "button", class: "bouton", onclick: () => location.reload() }, "Recharger la page")];
    }
    if (mien !== rendu) return;
    if (index) menu(actif);
    contenu.replaceChildren(...page.filter(Boolean));
    if (haut) scrollTo(0, 0);
    if (voulue === "archives" && haut && matchMedia("(hover: hover)").matches) document.getElementById("q")?.focus();
  }
  addEventListener("hashchange", () => {
    if (location.hash === "#contenu") { contenu.focus(); return; }
    montres = PAR_PAGE; afficher();
  });
  // De retour sur la page plus tard : on relit les news publiées entre-temps.
  let vu = Date.now();
  document.addEventListener("visibilitychange", () => {
    if (document.hidden || Date.now() - vu < 10 * 60e3) return;
    vu = Date.now(); index = null; cacheMois.clear(); afficher(false);
  });
  afficher();
})();
