import sqlite3
import pandas as pd

def initialiser_oracle():
    print("Démarrage de l'initialisation de l'Oracle SQLite...\n")
    
    # 1. Connexion (Créera le fichier 'oracle_estampes.db' s'il n'existe pas)
    connexion = sqlite3.connect('oracle_estampes.db')
    curseur = connexion.cursor()
    
    # 2. Création de la table (Le schéma de notre base)
    # L'instruction "IF NOT EXISTS" est une bonne pratique de Data Engineer
    curseur.execute('''
    CREATE TABLE IF NOT EXISTS historique_prix (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        artiste TEXT NOT NULL,
        titre TEXT,
        technique TEXT,
        hauteur_cm REAL,
        largeur_cm REAL,
        prix_reference_moyen REAL NOT NULL,
        fiabilite_prix INTEGER
    )
    ''')
    
    # 3. On vide la table au cas où tu relances le script plusieurs fois
    curseur.execute('DELETE FROM historique_prix')
    
    # 4. Injection des données de "Seed" (Nos données de test)
    donnees_test = [
        # Une fameuse litho de Dali, format classique 65x50cm, qui vaut environ 250€
        ("Salvador Dali", "La Chevauchée", "Lithographie", 65.0, 50.0, 250.0, 4),
        
        # Une sérigraphie de Vasarely, souvent sous-évaluée en province
        ("Victor Vasarely", "Zebra", "Sérigraphie", 70.0, 70.0, 400.0, 5),
        
        # Une petite eau-forte de Bernard Buffet
        ("Bernard Buffet", "Le clown", "Eau-forte", 31.0, 24.0, 150.0, 3)
    ]
    
    print(f"Injection de {len(donnees_test)} œuvres de référence dans la base...")
    
    curseur.executemany('''
    INSERT INTO historique_prix (artiste, titre, technique, hauteur_cm, largeur_cm, prix_reference_moyen, fiabilite_prix)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', donnees_test)
    
    # On valide (commit) les changements !
    connexion.commit()
    print("✅ Base de données initialisée et sauvegardée avec succès.")

    # 5. TEST DE LECTURE : On utilise Pandas pour vérifier que la donnée est bien là
    print("\n--- CONTENU ACTUEL DE L'ORACLE ---")
    df_oracle = pd.read_sql_query("SELECT * FROM historique_prix", connexion)
    print(df_oracle.to_string(index=False))

    # Fermeture propre de la connexion
    connexion.close()

if __name__ == "__main__":
    initialiser_oracle()
