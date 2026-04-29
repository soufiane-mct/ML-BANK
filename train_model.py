import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report
import joblib
import os

def train_advanced_model():
    if not os.path.exists('morocco_pro_transactions.csv'):
        print("Error: morocco_pro_transactions.csv not found.")
        return

    df = pd.read_csv('morocco_pro_transactions.csv')
    print("Professional data loaded. Features count:", len(df.columns))

    # Define features to use
    categorical_features = ['canal', 'type_operation', 'pays_destination', 'ville', 'profession']
    numeric_features = [
        'montant', 'age', 'revenu_mensuel', 'montant_moyen_transaction', 
        'std_montant_transaction', 'frequence_mensuelle', 'plafond_virement',
        'beneficiaires_habituels', 'pays_habituels', 'canaux_habituels', 
        'age_compte_jours', 'score_confiance'
    ]
    
    X = df[categorical_features + numeric_features].copy()
    y = df['label']

    # Preprocessing
    encoders = {}
    for col in categorical_features:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        encoders[col] = le

    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    print("Training Professional RandomForest Model...")
    model = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)

    # Eval
    y_pred = model.predict(X_test)
    print("\nAdvanced Model Evaluation:")
    print(classification_report(y_test, y_pred))

    # Save
    joblib.dump(model, 'fraud_model_pro.joblib')
    joblib.dump(encoders, 'encoders_pro.joblib')
    print("\nProfessional Model saved to 'fraud_model_pro.joblib'.")

if __name__ == "__main__":
    train_advanced_model()
