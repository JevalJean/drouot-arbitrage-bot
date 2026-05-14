import requests
import json

def extracteur_final_drouot():
    url = "https://drouot.com/fr/s/__data.json?query=Huile+sur+toile&x-sveltekit-invalidated=001"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }

    print("Lancement de la raffinerie de données...\n")
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            # On récupère le grand tableau de données
            svelte_data = data.get("nodes", [])[2].get("data", [])
            
            index_des_lots = svelte_data[0].get("lots")
            tableau_pointeurs = svelte_data[index_des_lots]
            
            print(f"Extraction de {len(tableau_pointeurs)} lots réussie. Décryptage final en cours...\n")
            
            # --- NOTRE FONCTION MAGIQUE DE DÉCRYPTAGE ---
            def decoder(index):
                # Dans SvelteKit, l'index -1 signifie souvent "vide" (null)
                if index == -1:
                    return None
                # Si c'est un pointeur valide, on va chercher la vraie valeur dans le grand tableau
                if isinstance(index, int) and 0 <= index < len(svelte_data):
                    return svelte_data[index]
                # Par sécurité, si ce n'est pas un pointeur, on renvoie la valeur telle quelle
                return index

            # On crée notre liste de résultats finaux
            catalogue_propre = []
            
            # On boucle sur les 5 premiers lots (tu pourras enlever le [:5] plus tard pour tout aspirer)
            for pointeur_lot in tableau_pointeurs[:5]:
                lot_brut = svelte_data[pointeur_lot]
                
                # On construit notre dictionnaire avec nos propres colonnes propres
                lot_nettoye = {
                    "id": decoder(lot_brut.get("id")),
                    "estimation_basse": decoder(lot_brut.get("lowEstim")),
                    "estimation_haute": decoder(lot_brut.get("highEstim")),
                    "frais_acheteurs_pct": decoder(lot_brut.get("saleFees")),
                    "description": decoder(lot_brut.get("description"))
                }
                catalogue_propre.append(lot_nettoye)
            
            # Affichage du résultat final (L'aboutissement de notre extraction)
            for i, oeuvre in enumerate(catalogue_propre, 1):
                print(f"--- ŒUVRE N°{i} ---")
                print(f"ID : {oeuvre.get('id')}")
                print(f"Estimations : {oeuvre.get('estimation_basse')}€ - {oeuvre.get('estimation_haute')}€")
                print(f"Frais Acheteur : {oeuvre.get('frais_acheteurs_pct')}%")
                
                # On nettoie un peu la description pour l'affichage console (suppression des sauts de ligne)
                desc = str(oeuvre.get('description')).replace('\n', ' | ')
                print(f"Description : {desc[:120]}...\n") # On coupe à 120 caractères
            
        else:
            print(f"Erreur du serveur HTTP {response.status_code}.")
            
    except Exception as e:
        print(f"Erreur technique : {e}")

if __name__ == "__main__":
    extracteur_final_drouot()
