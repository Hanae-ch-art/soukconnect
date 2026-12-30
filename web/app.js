"use strict";
let panierId = null;

async function api(chemin, options) {
  const reponse = await fetch(chemin, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!reponse.ok) throw new Error((await reponse.json()).detail || reponse.status);
  return reponse.status === 204 ? null : reponse.json();
}

function prix(centimes) { return (centimes / 100).toFixed(2).replace(".", ",") + " DH"; }

async function chargerProduits() {
  const max = document.getElementById("prix-max").value;
  const requete = max ? `?prixMax=${Math.round(max * 100)}` : "";
  const produits = await api(`/api/v1/produits${requete}`);
  const zone = document.getElementById("produits");
  zone.replaceChildren();
  for (const produit of produits) {
    const carte = document.createElement("article");
    carte.className = "carte";
    const titre = document.createElement("h3");
    titre.textContent = produit.nom;
    const details = document.createElement("p");
    details.textContent = `${prix(produit.prix)} · ${produit.cooperative || ""}` +
      (produit.stock === null ? "" : ` · stock ${produit.stock}`);
    const bouton = document.createElement("button");
    bouton.textContent = "Ajouter au panier";
    bouton.disabled = !produit.disponible;
    bouton.addEventListener("click", () => ajouter(produit.sku));
    carte.append(titre, details, bouton);
    zone.append(carte);
  }
}

async function ajouter(sku) {
  if (!panierId) panierId = (await api("/api/v1/paniers", { method: "POST", body: "{}" })).id;
  const panier = await api(`/api/v1/paniers/${panierId}/lignes`, {
    method: "POST", body: JSON.stringify({ sku, quantite: 1 }),
  });
  const liste = document.getElementById("panier");
  liste.replaceChildren();
  for (const ligne of panier.lignes) {
    const item = document.createElement("li");
    item.textContent = `${ligne.quantite} × ${ligne.nom} — ${prix(ligne.sous_total)}`;
    liste.append(item);
  }
  document.getElementById("total-panier").textContent = `Sous-total : ${prix(panier.sous_total)}`;
}

async function commander() {
  const zone = document.getElementById("commande");
  try {
    const commande = await api("/api/v1/commandes", {
      method: "POST",
      body: JSON.stringify({
        panier_id: panierId, moyen: "carte",
        numero_carte: document.getElementById("carte").value,
      }),
    });
    zone.textContent = `Commande ${commande.numero} ${commande.statut} — ` +
      `total ${prix(commande.total)}, délai ${commande.delai_livraison_jours} jour(s).`;
    panierId = null;
    chargerProduits();
  } catch (erreur) { zone.textContent = erreur.message; }
}

async function demander() {
  const reponse = await api("/api/v1/assistant/questions", {
    method: "POST",
    body: JSON.stringify({ question: document.getElementById("question").value }),
  });
  document.getElementById("reponse").textContent = reponse.reponse;
  document.getElementById("sources").textContent =
    reponse.sources.length ? `Source : ${reponse.sources.join(", ")}` : "";
}

document.getElementById("filtrer").addEventListener("click", chargerProduits);
document.getElementById("commander").addEventListener("click", commander);
document.getElementById("demander").addEventListener("click", demander);
chargerProduits();
