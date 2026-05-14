from playwright.sync_api import sync_playwright
import re
import sqlite3
import time
import pandas as pd

def chercher_prix_catawiki(artiste):
    print(f"\n🌐 [CATAWIKI] Recherche des prix réels pour : {artiste}...")
    recherche = f"lithographie {artiste}".replace(" ", "+")
    
    # URL de recherche Catawiki (ventes terminées)
    url = f"https://www.catawiki.com/fr/s?q={recherche}&status=closed"

    prix_propres = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=100)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            viewport={'width': 1280, 'height': 800}
        )
        page = context.new_page()

        try:
            page.goto(url, timeout=30000)
            print("   ⏳ Chargement initial...")
            time.sleep(3) 

            # 1. Gestion agressive des cookies
            try:
                page.locator("button:has-text('Accepter'), button:has-text('Accept')").first.click(timeout=2000)
                print("   🍪 Bandeau de cookies détruit.")
            except:
                pass 

            # 2. LE SCROLL HUMAIN (Pour forcer l'affichage des prix cachés)
            print("   📜 Défilement de la page pour charger les résultats...")
            for i in range(3):
                page.mouse.wheel(0, 1000) # On scrolle vers le bas
                time.sleep(1)

            # 3. L'EXTRACTION BLINDÉE
            texte_complet = page.inner_text("body")
            
            # La nouvelle Regex capte : "€ 1500", "€1500", "1 500 €", "1500€"
            matches = re.findall(r'€\s*([\d\s\xa0\u202f]+)|([\d\s\xa0\u202f]+)\s*€', texte_complet)
            
            for match_group in matches:
                # Récupère le chiffre, qu'il soit avant ou après le symbole €
                brut = match_group[0] if match_group[0] else match_group[1]
                
                # On nettoie tous les types d'espaces possibles
                clean_price = re.sub(r'[\s\xa0\u202f]', '', brut)
                
                try:
                    valeur = float(clean_price)
                    # Sécurité : on ignore les petites sommes (frais de port) et les aberrations
                    if 30 < valeur < 50000:
                        prix_propres.append(valeur)
                except:
                    pass

        except Exception as e:
            print(f"❌ Erreur réseau : {e}")
        finally:
            browser.close()

    if not prix_propres:
        print(f"⚠️ Aucun prix trouvé. (Peut-être qu'il n'y a pas d'historique sur ce site pour cet artiste).")
        return None, 0

    # On calcule la vraie moyenne du marché
    prix_moyen = sum(prix_propres) / len(prix_propres)
    fiabilite = min(len(prix_propres), 5) 

    print(f"✅ Succès ! {len(prix_propres)} ventes réelles capturées.")
    print(f"💰 Vraie Valeur du Marché : {round(prix_moyen, 2)} €")
    return round(prix_moyen, 2), fiabilite

def mettre_a_jour_oracle(artiste):
    prix_moyen, fiabilite = chercher_prix_catawiki(artiste)
    
    if prix_moyen:
        try:
            connexion = sqlite3.connect('oracle_estampes.db')
            curseur = connexion.cursor()
            
            # On écrase la simulation !
            curseur.execute('''
            UPDATE historique_prix 
            SET prix_reference_moyen = ?, fiabilite_prix = ? 
            WHERE artiste = ?
            ''', (prix_moyen, fiabilite, artiste.upper()))
            
            connexion.commit()
            print(f"💾 L'Oracle a été mis à jour avec la réalité du marché !")
            connexion.close()
        except Exception as e:
            print(f"Erreur DB : {e}")

if __name__ == "__main__":
    print("🚀 SOURCING V2 (SCROLL & REGEX BLINDÉE)")
    print("-" * 50)
    
    cibles = ["PIERRE SOULAGES", "ANTONI TAPIES", "LEON DANCHIN"]
    
    for cible in cibles:
        mettre_a_jour_oracle(cible)
        time.sleep(2) 

    print("\n--- ÉTAT DE L'ORACLE ---")
    conn = sqlite3.connect('oracle_estampes.db')
    df = pd.read_sql_query("SELECT artiste, prix_reference_moyen FROM historique_prix ORDER BY id DESC LIMIT 5", conn)
    print(df.to_string(index=False))
    conn.close()
