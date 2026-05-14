import pandas as pd
import re

def raffinerie_art():
    print("Démarrage de la raffinerie Pandas...\n")

    # 1. On simule l'arrivée des données de notre scraper (tes 5 résultats)
    donnees_brutes = [
        {"id": 33330790, "est_basse": 70, "est_haute": 100, "frais_pct": 24.6, "desc": "«Portrait du Christ». Huile sur toile. XIXème. 52X45 cm. Restauration..."},
        {"id": 33330800, "est_basse": 100, "est_haute": 150, "frais_pct": 24.6, "desc": "Ecole française. \"paysage\". Huile sur toile. XIXème. 46X61 cm. Restauration..."},
        {"id": 33245605, "est_basse": 500, "est_haute": 800, "frais_pct": 25.0, "desc": "Le retour du fils prodigue  | huile sur toile | 18ème siècle | 94 x 90 cm | (Restaurations)..."},
        {"id": 33330678, "est_basse": 80, "est_haute": 120, "frais_pct": 24.6, "desc": "\"paysage au lac\". Ecole suisse. Huile sur toile. XIXème. 33X24 cm..."},
        {"id": 33245626, "est_basse": 300, "est_haute": 500, "frais_pct": 25.0, "desc": "Ecole française du 19ème siècle | La fileuse séduite | Huile sur toile | 42x 33 cm |  | (OH)..."}
    ]

    # 2. On transforme le dictionnaire en DataFrame (un tableau Excel sous stéroïdes)
    df = pd.DataFrame(donnees_brutes)
    
    # 3. EXTRACTION MAGIQUE DES DIMENSIONS (Regex)
    # On crée deux nouvelles colonnes en extrayant les données de la description
    pattern_dimensions = r'(?i)(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*cm'
    df[['hauteur_cm', 'largeur_cm']] = df['desc'].str.extract(pattern_dimensions)

    # 4. On convertit ces nouvelles colonnes de texte en vrais nombres (float)
    df['hauteur_cm'] = df['hauteur_cm'].astype(float)
    df['largeur_cm'] = df['largeur_cm'].astype(float)

    # 5. CALCUL FINANCIER (Le début de ton Bot d'Arbitrage)
    # On calcule le coût réel d'acquisition si tu gagnes à l'estimation basse
    df['cout_total_est_basse'] = df['est_basse'] * (1 + (df['frais_pct'] / 100))

    # --- AFFICHAGE DU RÉSULTAT ---
    # On sélectionne les colonnes intéressantes à afficher
    df_propre = df[['id', 'hauteur_cm', 'largeur_cm', 'est_basse', 'frais_pct', 'cout_total_est_basse']]
    
    print(df_propre.to_string(index=False))
    print("\nExtraction terminée avec succès !")

if __name__ == "__main__":
    raffinerie_art()
