import pandas as pd
import joblib
import sys
import os

def load_assets():
    if not os.path.exists('fraud_model.joblib') or not os.path.exists('encoders.joblib'):
        print("Error: Model or encoders not found. Run train_model.py first.")
        return None, None
    
    model = joblib.load('fraud_model.joblib')
    encoders = joblib.load('encoders.joblib')
    return model, encoders

def predict_fraud(df_input):
    model, encoders = load_assets()
    if model is None:
        return None
    
    # Preprocess
    X = df_input[['amount', 'bank', 'city', 'category', 'transaction_type']].copy()
    
    for col, le in encoders.items():
        # Handle unseen labels by mapping them to the first label if not present
        # In a real system, we'd handle this better (e.g., 'Unknown' category)
        X[col] = X[col].apply(lambda x: x if x in le.classes_ else le.classes_[0])
        X[col] = le.transform(X[col])
    
    # Predict
    probabilities = model.predict_proba(X)[:, 1]
    predictions = model.predict(X)
    
    df_result = df_input.copy()
    df_result['fraud_probability'] = probabilities
    df_result['is_fraud_predicted'] = predictions
    
    return df_result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python predict.py <input_csv>")
    else:
        input_file = sys.argv[1]
        if not os.path.exists(input_file):
            print(f"Error: {input_file} not found.")
        else:
            df = pd.read_csv(input_file)
            result = predict_fraud(df)
            if result is not None:
                output_file = "predictions_" + input_file
                result.to_csv(output_file, index=False)
                print(f"Predictions saved to {output_file}")
                print(result[['transaction_id', 'amount', 'is_fraud_predicted']].head())
