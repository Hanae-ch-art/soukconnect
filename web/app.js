"use strict";

// Interface SoukConnect : aucun framework, fetch + textContent
// (jamais innerHTML avec des données de l'API, pour éviter le XSS).

let panierId = null;
let produits = [];

const $ = (id) => document.getElementById(id);

async function api(chemin, options = {}) {
  const reponse = await fetch(chemin, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!reponse.ok) {
    const corps = await reponse.json().catch(() => ({}));
    throw new Error(corps.detail || `Erreur ${reponse.status}`);
  }
  return reponse.status === 204 ? null : reponse.json();
}

function prix(centimes) {
  return (centimes / 100)
    .toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " DH";
}

const TYPES = { en_stock: "En stock", sur_mesure: "Sur mesure", numerique: "Numérique" };

function carteProduit(produit) {
  const carte = document.createElement("article");
  carte.className = "carte";
  const titre = document.createElement("h3");
  titre.textContent = produit.nom;
  const cooperative = document.createElement("p");
  cooperative.className = "cooperative";
  cooperative.textContent = produit.cooperative || "";
  const badges = document.createElement("div");
  badges.className = "badges";
  const etiquettes = [TYPES[produit.type], produit.categorie,
    produit.delai_livraison_jours === 0 ? "Livraison immédiate"
      : `Délai ${produit.delai_livraison_jours} jour(s)`];
  if (produit.stock !== null) {
    etiquettes.push(produit.stock > 0 ? `Stock : ${produit.stock}` : "Rupture de stock");
  }
  for (const texte of etiquettes.filter(Boolean)) {
    const badge = document.createElement("span");
    badge.className = "badge" + (texte === "Rupture de stock" ? " rupture" : "");
    badge.textContent = texte;
    badges.append(badge);
  }
  const montant = document.createElement("p");
  montant.className = "prix";
  montant.textContent = prix(produit.prix);
  const bouton = document.createElement("button");
  bouton.type = "button";
  bouton.textContent = produit.disponible ? "Ajouter au panier" : "Indisponible";
  bouton.disabled = !produit.disponible;
  bouton.addEventListener("click", () => ajouter(produit.sku));
  carte.append(titre, cooperative, badges, montant, bouton);
  return carte;
}

function afficherProduits() {
  const tri = $("tri").value;
  const tries = [...produits].sort((a, b) =>
    tri === "nom" ? a.nom.localeCompare(b.nom, "fr")
      : tri === "prix-desc" ? b.prix - a.prix : a.prix - b.prix);
  $("produits").replaceChildren(...tries.map(carteProduit));
  $("resultat").textContent = `${tries.length} produit(s)`;
}

async function chargerProduits() {
  const parametres = new URLSearchParams();
  if ($("recherche").value.trim()) parametres.set("q", $("recherche").value.trim());
  if ($("categorie").value) parametres.set("categorie", $("categorie").value);
  if ($("prix-max").value) parametres.set("prixMax", Math.round($("prix-max").value * 100));
  try {
    produits = await api(`/api/v1/produits?${parametres}`);
    afficherProduits();
  } catch (erreur) {
    $("resultat").textContent = erreur.message;
  }
}

async function chargerCategories() {
  const racine = await api("/api/v1/categories");
  const noms = [];
  (function parcourir(categorie) {
    for (const enfant of categorie.enfants) {
      noms.push(enfant.nom);
      parcourir(enfant);
    }
  })(racine);
  for (const nom of noms) {
    const option = document.createElement("option");
    option.value = nom;
    option.textContent = nom;
    $("categorie").append(option);
  }
}

function afficherPanier(panier) {
  $("compteur-panier").textContent = panier.nombre_articles;
  $("panier-vide").hidden = panier.lignes.length > 0;
  $("total-panier").textContent = prix(panier.sous_total);
  const liste = $("lignes-panier");
  liste.replaceChildren();
  for (const ligne of panier.lignes) {
    const item = document.createElement("li");
    const libelle = document.createElement("span");
    libelle.textContent = `${ligne.nom} — ${prix(ligne.sous_total)}`;
    const quantite = document.createElement("span");
    quantite.className = "quantite";
    const moins = document.createElement("button");
    moins.type = "button"; moins.textContent = "−";
    moins.addEventListener("click", () => changerQuantite(ligne, -1));
    const nombre = document.createElement("span");
    nombre.textContent = ligne.quantite;
    const plus = document.createElement("button");
    plus.type = "button"; plus.textContent = "+";
    plus.addEventListener("click", () => changerQuantite(ligne, 1));
    quantite.append(moins, nombre, plus);
    item.append(libelle, quantite);
    liste.append(item);
  }
}

async function assurerPanier() {
  if (!panierId) {
    const panier = await api("/api/v1/paniers", {
      method: "POST",
      body: JSON.stringify({
        nom: $("nom").value, email: $("email").value, ville: $("ville").value,
      }),
    });
    panierId = panier.id;
  }
  return panierId;
}

async function ajouter(sku) {
  try {
    const id = await assurerPanier();
    afficherPanier(await api(`/api/v1/paniers/${id}/lignes`, {
      method: "POST", body: JSON.stringify({ sku, quantite: 1 }),
    }));
    ouvrirPanier();
  } catch (erreur) {
    $("resultat").textContent = erreur.message;
  }
}

// L'API ajoute ou retire une ligne entière : on reconstruit la quantité.
async function changerQuantite(ligne, delta) {
  try {
    await api(`/api/v1/paniers/${panierId}/lignes/${ligne.sku}`, { method: "DELETE" });
    const nouvelle = ligne.quantite + delta;
    const panier = nouvelle > 0
      ? await api(`/api/v1/paniers/${panierId}/lignes`, {
          method: "POST", body: JSON.stringify({ sku: ligne.sku, quantite: nouvelle }),
        })
      : await api(`/api/v1/paniers/${panierId}`);
    afficherPanier(panier);
  } catch (erreur) {
    afficherMessage(erreur.message, false);
    afficherPanier(await api(`/api/v1/paniers/${panierId}`));
  }
}

function afficherMessage(texte, succes) {
  const zone = $("message-commande");
  zone.textContent = texte;
  zone.className = succes ? "succes" : "erreur";
}

async function commander(evenement) {
  evenement.preventDefault();
  if (!panierId) {
    afficherMessage("Votre panier est vide.", false);
    return;
  }
  const moyen = $("moyen").value;
  try {
    const commande = await api("/api/v1/commandes", {
      method: "POST",
      body: JSON.stringify({
        panier_id: panierId, moyen,
        numero_carte: moyen === "carte" ? $("carte").value : null,
        telephone: moyen === "mobile" ? $("telephone").value : null,
      }),
    });
    afficherMessage(
      `Commande ${commande.numero} ${commande.statut} — total ${prix(commande.total)} ` +
      `(dont ${prix(commande.frais_livraison)} de livraison), ` +
      `délai ${commande.delai_livraison_jours} jour(s).`, true);
    panierId = null;
    afficherPanier({ lignes: [], nombre_articles: 0, sous_total: 0 });
    chargerProduits();
  } catch (erreur) {
    afficherMessage(erreur.message, false);
  }
}

function bulle(texte, qui, sources = []) {
  const element = document.createElement("div");
  element.className = `bulle ${qui}`;
  element.textContent = texte;
  if (sources.length) {
    const source = document.createElement("span");
    source.className = "sources";
    source.textContent = `Source : ${sources.join(", ")}`;
    element.append(source);
  }
  $("conversation").append(element);
  element.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function demander(evenement) {
  evenement.preventDefault();
  const question = $("question").value.trim();
  if (!question) return;
  bulle(question, "client");
  $("question").value = "";
  try {
    const reponse = await api("/api/v1/assistant/questions", {
      method: "POST", body: JSON.stringify({ question }),
    });
    bulle(reponse.reponse, "assistant", reponse.sources);
  } catch (erreur) {
    bulle(erreur.message, "assistant");
  }
}

function ouvrirPanier() {
  $("panier").classList.add("ouvert");
  $("voile").hidden = false;
}
function fermerPanier() {
  $("panier").classList.remove("ouvert");
  $("voile").hidden = true;
}

$("filtres").addEventListener("submit", (e) => { e.preventDefault(); chargerProduits(); });
$("tri").addEventListener("change", afficherProduits);
$("commande-formulaire").addEventListener("submit", commander);
$("formulaire-question").addEventListener("submit", demander);
$("ouvrir-panier").addEventListener("click", ouvrirPanier);
$("fermer-panier").addEventListener("click", fermerPanier);
$("voile").addEventListener("click", fermerPanier);
$("moyen").addEventListener("change", () => {
  $("champ-carte").hidden = $("moyen").value !== "carte";
  $("champ-telephone").hidden = $("moyen").value !== "mobile";
});

chargerCategories().catch(() => {});
chargerProduits();
