/*
 * Réglages du site Hookline : le seul fichier à modifier pour changer de serveur.
 * Hookline site settings: the only file to edit to point at another server.
 *
 * API_BASE      serveur des licences et des téléchargements (kmcpg.net)
 * PRODUCT_URL   page des licences payantes, montrée quand les licences gratuites sont épuisées
 *
 * Démo sans serveur : ajoutez ?mock=open, ?mock=full ou ?mock=error à l'adresse de la page.
 */
window.HOOKLINE_CONFIG = {
  API_BASE: 'https://kmcpg.net',
  PRODUCT_URL: 'https://kmcpg.net/produits/hookline'
};
