import pandas as pd
import sqlite3
import re
from collections import Counter

def generer_rapport_marche():
    print("📡 Démarrage du Radar de Marché (Extraction NER)...\n")

    # 1. Chargement de notre Oracle pour savoir qui on connait déjà
    try:
        conn = sqlite3.connect('oracle_estampes.db')
        df_oracle = pd.read_sql_query("SELECT artiste FROM historique_prix", conn)
        # On passe tout en majuscules pour faciliter la comparaison
        artistes_connus = [a.upper() for a in df_oracle['artiste'].tolist()]
        conn.close()
    except Exception as e:
        print("Erreur de lecture de l'Oracle. As-tu bien lancé creation_oracle.py ?")
        return

    # 2. Chargement des 500 lots aspirés sur Drouot
    try:
        df_drouot = pd.read_csv('base_arbitrage_drouot.csv', sep=';')
    except FileNotFoundError:
        print("Erreur : base_arbitrage_drouot.csv introuvable.")
        return

    artistes_extraits = []

    # 3. L'EXTRACTION INTELLIGENTE (Regex NLP)
    print("Analyse linguistique des descriptions en cours...")
    
    for desc in df_drouot['description_brute'].dropna():
        # A. Nettoyage : on enlève les guillemets ou espaces au tout début
        desc_propre = re.sub(r'^["\'«»\s]+', '', str(desc))
        
        # B. La Regex Magique : On capture tout ce qui est au début, 
        # jusqu'à la première parenthèse (date), tiret, virgule, point ou barre verticale.
        # Sur Drouot, l'artiste est quasiment toujours le premier mot.
        pattern_ner = r"^([A-ZÀ-Ÿ][a-zA-ZÀ-ÿ\s\-\']+?)(?:\s*\(|\s*-|\s*,|\s*\.|\s*\||:|$)"
        match = re.match(pattern_ner, desc_propre)
        
        if match:
            artiste_potentiel = match.group(1).strip().upper() # On normalise en MAJUSCULES
            
            # C. Filtre anti-bruit : on ignore les mots génériques ou trop courts
            mots_interdits = r'(?i)ecole|école|lithographie|gravure|affiche|lot|anonyme|d\'après|daprès|attribué'
            if len(artiste_potentiel) > 3 and not re.search(mots_interdits, artiste_potentiel):
                artistes_extraits.append(artiste_potentiel)

    # 4. STATISTIQUES ET COMPTAGE
    compteur_artistes = Counter(artistes_extraits)
    top_artistes = compteur_artistes.most_common(20) # On prend le Top 20 du jour
    
    artistes_orphelins = 0

    # 5. AFFICHAGE DU RAPPORT STRATÉGIQUE
    print("\n" + "="*60)
    print("📊 RAPPORT DU CHALUTIER - TENDANCES DU JOUR")
    print("="*60)
    print(f"Lots analysés         : {len(df_drouot)}")
    print(f"Artistes identifiés   : {len(compteur_artistes)} (uniques)")
    print("-" * 60)
    print("🏆 TOP 20 DES ARTISTES LES PLUS VENDUS AUJOURD'HUI :\n")
    
    # On compare chaque artiste trouvé avec notre base SQLite
    for artiste, occurences in top_artistes:
        # On vérifie si un de nos artistes connus est "contenu" dans le nom extrait 
        # (ex: "DALI" est contenu dans "SALVADOR DALI")
        est_connu = any(connu in artiste or artiste in connu for connu in artistes_connus)
        
        if est_connu:
            tag = "✅ [EN BASE]"
        else:
            tag = "❌ [ORPHELIN]"
            artistes_orphelins += 1
            
        # Formatage propre pour la console
        print(f"{tag.ljust(15)} {artiste[:25].ljust(25)} : {occurences} lots")

    print("-" * 60)
    print(f"💡 Diagnostic : Sur le Top 20 d'aujourd'hui, {artistes_orphelins} artistes sont manquants dans ton Oracle.")
    print("="*60)

if __name__ == "__main__":
    generer_rapport_marche()
