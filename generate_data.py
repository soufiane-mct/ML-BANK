import pandas as pd
import numpy as np
import random
import uuid
from datetime import datetime, timedelta

# Constants for Morocco professional context
BANKS = ["Attijariwafa Bank", "Banque Populaire", "BMCE Bank of Africa", "Societe Generale Maroc", "CIH Bank", "BMCI", "Credit Agricole du Maroc"]
CITIES = ["Casablanca", "Rabat", "Marrakech", "Fes", "Tangier", "Agadir", "Meknes", "Oujda", "Kenitra", "Tetouan"]
PROFESSIONS = ["Ingenieur", "Enseignant", "Commercant", "Medecin", "Etudiant", "Retraite", "Fonctionnaire", "Cadre", "Salarie", "Entrepreneur"]
CHANNELS = ["Mobile", "Web", "Agence", "GAB"]
OP_TYPES = ["Virement", "Paiement", "Retrait", "Recharge"]
COUNTRIES = ["Maroc", "France", "Espagne", "Italie", "USA", "EAU", "Turquie"]

def generate_pro_data(n_samples=5000):
    np.random.seed(42)
    data = []
    start_date = datetime(2025, 1, 1)
    
    for i in range(n_samples):
        # 1. Identity & Profile
        client_id = f"CL-{random.randint(10000, 99999)}"
        age = random.randint(18, 85)
        ville = random.choice(CITIES)
        profession = random.choice(PROFESSIONS)
        
        # Income logic based on profession
        if profession == "Medecin": revenu = random.randint(15000, 50000)
        elif profession == "Etudiant": revenu = random.randint(500, 3000)
        elif profession == "Entrepreneur": revenu = random.randint(10000, 100000)
        else: revenu = random.randint(4000, 15000)
        
        # 2. Historical behavior
        montant_moyen = revenu * random.uniform(0.05, 0.2)
        std_montant = montant_moyen * 0.3
        frequence = random.randint(5, 40)
        plafond = random.choice([5000, 10000, 20000, 50000])
        score_confiance = random.randint(60, 100)
        age_compte = random.randint(30, 5000)
        
        # 3. Current Transaction
        transaction_id = f"TRX-{str(uuid.uuid4())[:8].upper()}"
        montant = round(random.uniform(10, 20000), 2)
        date_heure = start_date + timedelta(seconds=random.randint(0, 365*24*3600))
        canal = random.choice(CHANNELS)
        op_type = random.choice(OP_TYPES)
        beneficiaire = f"PARTNER-{random.randint(100, 999)}"
        pays_dest = random.choice(COUNTRIES)
        
        # 4. Flags
        is_habitual_ben = 1 if random.random() > 0.3 else 0
        is_habitual_country = 1 if pays_dest == "Maroc" else (1 if random.random() > 0.8 else 0)
        is_habitual_channel = 1 if random.random() > 0.2 else 0
        
        # 5. Fraud Logic & Alerts
        label = 0
        score_total = random.randint(0, 30)
        criticite = "LOW"
        motifs = []
        rules = []
        
        # Fraud Patterns
        if montant > plafond:
            score_total += 40
            rules.append("PLAFOND_DEPASSE")
            motifs.append("Montant superieur au plafond")
            
        if age > 70 and canal == "Mobile" and montant > 5000:
            score_total += 30
            rules.append("AGE_CANAL_ANOMALIE")
            motifs.append("Usage mobile inhabituel pour cet age")
            
        if pays_dest != "Maroc" and is_habitual_country == 0:
            score_total += 25
            rules.append("PAYS_INCONNU")
            
        if montant > (montant_moyen * 5):
            score_total += 35
            rules.append("MONTANT_ANORMAL")
            motifs.append("Ecart important par rapport a la moyenne")

        # Labeling
        if score_total > 85:
            label = 1
            criticite = "CRITICAL"
        elif score_total > 65:
            label = random.choice([0, 1])
            criticite = "HIGH"
        elif score_total > 45:
            criticite = "MEDIUM"
        else:
            criticite = "LOW"
            
        alerte_id = f"ALT-{random.randint(1000, 9999)}" if score_total > 45 else ""
        
        data.append([
            label, alerte_id, score_total, criticite, " | ".join(motifs) if motifs else "RAS", 
            " | ".join(rules) if rules else "NONE",
            transaction_id, client_id, montant, "MAD", date_heure, canal, op_type,
            beneficiaire, pays_dest, age, ville, profession, revenu, 
            round(montant_moyen, 2), round(std_montant, 2), frequence, plafond,
            is_habitual_ben, is_habitual_country, is_habitual_channel, age_compte, score_confiance
        ])
        
    cols = [
        "label", "alerte_id", "score_total", "criticite", "motif_principal", "regles_declenchees",
        "transaction_id", "client_id", "montant", "devise", "date_heure", "canal", "type_operation",
        "beneficiaire", "pays_destination", "age", "ville", "profession", "revenu_mensuel",
        "montant_moyen_transaction", "std_montant_transaction", "frequence_mensuelle", "plafond_virement",
        "beneficiaires_habituels", "pays_habituels", "canaux_habituels", "age_compte_jours", "score_confiance"
    ]
    
    df = pd.DataFrame(data, columns=cols)
    return df

if __name__ == "__main__":
    print("Generating Professional Moroccan Bank Data...")
    df = generate_pro_data(10000)
    df.to_csv("morocco_pro_transactions.csv", index=False)
    print(f"Generated {len(df)} records with {len(df.columns)} features.")
    print(f"Fraud flagged: {df['label'].sum()} ({round(df['label'].mean()*100, 2)}%)")
