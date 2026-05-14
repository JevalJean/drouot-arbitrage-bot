import requests
import json
import pandas as pd
import re
import time
import random

def extraire_donnees_multipage(pages_a_scraper=5):
    print(f"Étape 1/3 : Extraction massive en cours (Cible : {pages_a_scraper} pages)...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }

    catalogue_global = []

    # 1. LA BOUCLE DE PAGINATION
    for page in range(1, pages_a_scraper + 1):
        print(f"\n-> Aspiration de la page {page}/{pages_a_scraper}...")
        
        url = f"https://drouot.com/fr/s/__data.json?query=Lithographie&p={page}&x-sveltekit-invalidated=001"

        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                print(f"⚠️ Alerte : Le serveur a bloqué la requête (Erreur {response.status_code}). On arrête.")
                break
                
            data = response.json()
            svelte_data = data.get("nodes", [])[2].get("data", [])
            
            index_des_lots = svelte_data[0].get("lots")
            tableau_pointeurs = svelte_data[index_des_lots]
            
            def decoder(index):
                if index == -1: return None
                if isinstance(index, int) and 0 <= index < len(svelte_data): return svelte_data[index]
                return index

            lots_extraits = 0
            for pointeur_lot in tableau_pointeurs:
                lot_brut = svelte_data[pointeur_lot]
                lot_nettoye = {
                    "id_drouot": decoder(lot_brut.get("id")),
                    "estimation_basse": decoder(lot_brut.get("lowEstim")),
                    "estimation_haute": decoder(lot_brut.get("highEstim")),
                    "frais_acheteurs_pct": decoder(lot_brut.get("saleFees")),
                    "description_brute": decoder(lot_brut.get("description"))
                }
                catalogue_global.append(lot_nettoye)
                lots_extraits += 1
                
            print(f"   ✅ {lots_extraits} lots extraits sur cette page.")

            # LE DÉLAI FURTIF ANTI-BOT
            if page < pages_a_scraper:
                delai = random.uniform(1.5, 3.5)
                print(f"   ⏳ Pause furtive de {round(delai, 1)} secondes...")
                time.sleep(delai)

        except Exception as e:
            print(f"❌ Erreur technique sur la page {page} : {e}")
            break 

    print(f"\n✅ FIN DE L'EXTRACTION : {len(catalogue_global)} lots aspirés au total.")
    return catalogue_global


def nettoyer_donnees(catalogue_brut):
    print("Étape 2/3 : Nettoyage et transformation avec Pandas...")
    if not catalogue_brut:
        return None
        
    df = pd.DataFrame(catalogue_brut)
    
    # Extraction des dimensions (Regex)
    pattern_dimensions = r'(?i)(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*cm'
    df[['hauteur_cm', 'largeur_cm']] = df['description_brute'].str.extract(pattern_dimensions)
    
    # Correction des virgules pour Python
    df['hauteur_cm'] = df['hauteur_cm'].str.replace(',', '.')
    df['largeur_cm'] = df['largeur_cm'].str.replace(',', '.')
    
    df['hauteur_cm'] = df['hauteur_cm'].astype(float)
    df['largeur_cm'] = df['largeur_cm'].astype(float)

    # Calculs financiers
    df['cout_total_est_basse'] = df['estimation_basse'] * (1 + (df['frais_acheteurs_pct'] / 100))
    df['cout_total_est_haute'] = df['estimation_haute'] * (1 + (df['frais_acheteurs_pct'] / 100))

    colonnes_finales = [
        'id_drouot', 'hauteur_cm', 'largeur_cm', 
        'estimation_basse', 'estimation_haute', 'frais_acheteurs_pct', 
        'cout_total_est_basse', 'cout_total_est_haute', 'description_brute'
    ]
    return df[colonnes_finales]


def exporter_csv(df, nom_fichier="base_arbitrage_drouot.csv"):
    print(f"Étape 3/3 : Sauvegarde dans le fichier {nom_fichier}...")
    if df is not None and not df.empty:
        df.to_csv(nom_fichier, index=False, sep=';', encoding='utf-8-sig')
        print("✅ Pipeline terminée avec succès ! Le fichier est prêt.")
    else:
        print("❌ Aucune donnée à sauvegarder.")


# --- LE POINT D'ENTRÉE ---
if __name__ == "__main__":
    t0 = time.time()
    
    # Extraction dynamique sur 5 pages !
    donnees_brutes = extraire_donnees_multipage(pages_a_scraper=5) 
    
    dataframe_propre = nettoyer_donnees(donnees_brutes)
    exporter_csv(dataframe_propre)
    
    t1 = time.time()
    print(f"\nTemps d'exécution total : {round(t1 - t0, 2)} secondes.")
