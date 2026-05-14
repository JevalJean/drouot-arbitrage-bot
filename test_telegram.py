import requests

import os
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

def obtenir_chat_id():
    print("🔍 Recherche de ton téléphone sur le réseau Telegram...")
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    
    try:
        reponse = requests.get(url).json()
        # On fouille dans les données pour trouver le dernier message reçu par le bot
        chat_id = reponse['result'][-1]['message']['chat']['id']
        return chat_id
    except IndexError:
        print("⚠️ Le bot n'a reçu aucun message. Va sur Telegram et dis-lui 'Salut' d'abord !")
        return None
    except Exception as e:
        print(f"❌ Erreur de connexion : {e}")
        return None

def envoyer_alerte(chat_id, texte):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    donnees = {
        "chat_id": chat_id, 
        "text": texte,
        "parse_mode": "Markdown" # Pour pouvoir mettre du texte en gras/italique
    }
    requests.post(url, data=donnees)
    print("✅ Message envoyé avec succès dans l'hyperespace !")

if __name__ == "__main__":
    print("📡 INITIALISATION DU CANAL DE COMMUNICATION")
    print("-" * 50)
    
    mon_chat_id = obtenir_chat_id()
    
    if mon_chat_id:
        print(f"🔑 Ton Chat ID secret a été trouvé : {mon_chat_id}")
        
        message_test = (
            "🚨 *ALERTE SYSTÈME* 🚨\n\n"
            "Salut Boss ! Ton bot d'arbitrage est officiellement connecté à ton téléphone.\n"
            "Je suis prêt à scanner les marchés et à t'envoyer les pépites en temps réel. 💸"
        )
        
        envoyer_alerte(mon_chat_id, message_test)
