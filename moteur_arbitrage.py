import sqlite3
import pandas as pd
import re
import requests

# --- CONFIGURATION TELEGRAM ---
TOKEN = "8855097617:AAEZ1YduX4kHP4Sm8j6mfaFIF3A13DULsvM"
CHAT_ID = "8594956449"

def envoyer_alerte_telegram(message):
    """Envoie un message Push sur ton téléphone via Telegram."""
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    donnees = {
        "chat_id": CHAT_ID, 
        "text": message,
        "parse_mode": "Markdown" # Permet le gras (*texte*) et l'italique
    }
    try:
        requests.post(url, data=donnees)
    except Exception as e:
        print(f"❌ Impossible de joindre Telegram : {e}")

def lancer_algorithme_arbitrage():
    print("🧠 Démarrage du Moteur Quantitatif (V4 - Telegram Actif)...\n")

    connexion = sqlite3.connect('oracle_estampes.db')
    df_oracle = pd.read_sql_query("SELECT * FROM historique_prix", connexion)
    connexion.close()

    artistes_cibles = df_oracle['artiste'].tolist()

    try:
        df_drouot = pd.read_csv('base_arbitrage_drouot.csv', sep=';')
    except FileNotFoundError:
        print("Erreur : CSV Drouot introuvable.")
        return

    opportunites = []
    lots_rejetes_bruit = 0
    print("🔍 Scan des lots et analyse sémantique en cours...\n")

    for index, lot in df_drouot.iterrows():
        description = str(lot['description_brute'])
        
        # A. Détection de l'artiste
        artiste_trouve = None
        for artiste in artistes_cibles:
            if re.search(artiste, description, re.IGNORECASE):
                artiste_trouve = artiste
                break
        
        if not artiste_trouve:
            continue
            
        donnees_oracle = df_oracle[df_oracle['artiste'] == artiste_trouve].iloc[0]
        
        # B. Logique des dimensions
        match_dimension = False
        if pd.isna(donnees_oracle['hauteur_cm']) or pd.isna(donnees_oracle['largeur_cm']):
            match_dimension = True 
        elif pd.isna(lot['hauteur_cm']) or pd.isna(lot['largeur_cm']):
            match_dimension = False
        else:
            tolerance = 3.0
            h_match = abs(lot['hauteur_cm'] - donnees_oracle['hauteur_cm']) <= tolerance
            l_match = abs(lot['largeur_cm'] - donnees_oracle['largeur_cm']) <= tolerance
            match_dimension = h_match and l_match

        # C. LE BOUCLIER ANTI-BRUIT
        if match_dimension:
            mots_toxiques = [
                r'\baffiche\b', r'\bposter\b', r"d'après", r"daprès", r"d apres", 
                r'\breproduction\b', r'\bcopie\b', r"dans le goût", r"attribué", 
                r'\bfac-similé\b'
            ]
            
            est_toxique = False
            for mot_regex in mots_toxiques:
                if re.search(mot_regex, description, re.IGNORECASE):
                    est_toxique = True
                    break 
            
            if est_toxique:
                lots_rejetes_bruit += 1
                continue

            # D. LE CALCUL DE RENTABILITÉ
            prix_cible_oracle = donnees_oracle['prix_reference_moyen']
            cout_acquisition_max = lot['cout_total_est_haute'] 
            
            if pd.isna(cout_acquisition_max) or cout_acquisition_max == 0:
                continue

            marge_nette_estimee = prix_cible_oracle - cout_acquisition_max
            
            if marge_nette_estimee > 0:
                roi_pct = (marge_nette_estimee / cout_acquisition_max) * 100
                
                print(f"🚨 OPPORTUNITÉ : {artiste_trouve} (+{round(marge_nette_estimee, 2)} €)")
                
                # --- FORMATAGE DU MESSAGE TELEGRAM ---
                alerte_msg = (
                    "🚨 *OPPORTUNITÉ D'ARBITRAGE* 🚨\n\n"
                    f"🎨 *Artiste :* {artiste_trouve}\n"
                    f"📏 *Format :* {lot['hauteur_cm']} x {lot['largeur_cm']} cm\n"
                    f"🛒 *Coût Achat (Estimé) :* {round(cout_acquisition_max, 2)} €\n"
                    f"💰 *Revente (Catawiki) :* {round(prix_cible_oracle, 2)} €\n"
                    f"🚀 *MARGE NETTE : +{round(marge_nette_estimee, 2)} €* (ROI: {round(roi_pct, 1)}%)\n\n"
                    f"🔗 *ID Drouot :* {lot['id_drouot']}"
                )
                
                # Envoi de l'alerte !
                envoyer_alerte_telegram(alerte_msg)
                opportunites.append(lot['id_drouot'])

    # E. LE RAPPORT DE FIN DE MISSION (Envoyé sur Telegram)
    if not opportunites:
        rapport = (
            "📉 *RAPPORT DE SENTINELLE*\n\n"
            "Scan terminé patron. Aucun arbitrage rentable pour le moment.\n"
            f"🛡️ *Lots toxiques bloqués :* {lots_rejetes_bruit}\n"
            "Je retourne dormir, mon capital est protégé. 💤"
        )
        envoyer_alerte_telegram(rapport)
        print("Scan terminé. Aucune opportunité. Rapport envoyé sur Telegram.")
    else:
        rapport = f"✅ *FIN DE SCAN*\nJ'ai trouvé {len(opportunites)} opportunité(s) que je t'ai envoyées ci-dessus. À toi de jouer !"
        envoyer_alerte_telegram(rapport)
        print(f"\n✅ {len(opportunites)} opportunités envoyées sur ton téléphone.")

if __name__ == "__main__":
    lancer_algorithme_arbitrage()
