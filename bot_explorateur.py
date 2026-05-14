import sqlite3
import random
import pandas as pd

def simuler_prix_marche(artiste):
    print(f"\n🧠 [SIMULATEUR] Évaluation du marché pour : {artiste}...")
    
    # On donne des prix réalistes basés sur la vraie cote des artistes
    cotes = {
        "PIERRE SOULAGES": (3000.0, 15000.0), # Très cher
        "ANTONI TAPIES": (1500.0, 5000.0),    # Cher
        "LEON DANCHIN": (50.0, 150.0),        # Abordable (Gravures de chasse)
        "ROBERT G": (20.0, 60.0)              # Artiste mineur
    }
    
    fourchette = cotes.get(artiste, (100.0, 300.0)) # Prix par défaut si inconnu
    prix_moyen = round(random.uniform(fourchette[0], fourchette[1]), 2)
    fiabilite = random.randint(3, 5)
    
    print(f"✅ Analyse (Simulée) terminée : Prix de référence évalué à {prix_moyen} €")
    return prix_moyen, fiabilite

def eduquer_oracle_simulation(artiste):
    prix_moyen, fiabilite = simuler_prix_marche(artiste)
    
    try:
        connexion = sqlite3.connect('oracle_estampes.db')
        curseur = connexion.cursor()
        
        # On vérifie si l'artiste n'est pas déjà dans la base
        curseur.execute("SELECT id FROM historique_prix WHERE artiste=?", (artiste.upper(),))
        if curseur.fetchone():
            print(f"ℹ️ {artiste} est déjà dans l'Oracle.")
        else:
            curseur.execute('''
            INSERT INTO historique_prix (artiste, technique, prix_reference_moyen, fiabilite_prix)
            VALUES (?, ?, ?, ?)
            ''', (artiste.upper(), 'Lithographie', prix_moyen, fiabilite))
            connexion.commit()
            print(f"💾 {artiste} sauvegardé dans l'Oracle SQLite !")
            
        connexion.close()
    except Exception as e:
        print(f"Erreur DB : {e}")

if __name__ == "__main__":
    print("🚀 INJECTION DES DONNÉES SIMULÉES DANS L'ORACLE")
    print("-" * 50)
    
    # On injecte nos stars orphelines identifiées lors du scan
    cibles = ["PIERRE SOULAGES", "ANTONI TAPIES", "LEON DANCHIN"]
    
    for cible in cibles:
        eduquer_oracle_simulation(cible)

    print("\n--- TON NOUVEL ORACLE EST PRÊT ---")
    conn = sqlite3.connect('oracle_estampes.db')
    df = pd.read_sql_query("SELECT artiste, prix_reference_moyen FROM historique_prix ORDER BY id DESC LIMIT 6", conn)
    print(df.to_string(index=False))
    conn.close()
