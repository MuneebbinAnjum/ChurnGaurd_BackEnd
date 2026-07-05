import pandas as pd
import os

# ================================================
# CONFIGURATION & FILE PATHS
# ================================================
DATA_FILE = 'data/churn_data.csv'   # Saved processed data
RAW_FILE = 'raw_churn.csv'          # Original raw dataset


# ================================================
# DATA LOADING & SAVING FUNCTIONS
# ================================================

def load_data():                                                # function named load_data
    """Load saved data or initialize from raw CSV."""                       
    if os.path.exists(DATA_FILE):                               #checks if already saved data exists
        print("Loading saved data...")
        return pd.read_csv(DATA_FILE)
    else:                                                       # if saved data isnot present checks for some data set i.e. raw_churn
        print("No saved data found. Looking for raw dataset...")
        if os.path.exists(RAW_FILE):
            print("Found raw_churn.csv. 🧹 Cleaning and loading...")
            df = pd.read_csv(RAW_FILE)
            return clean_data(df)
        else:
            print("Warning: No data found.")                    # if both don't found ask user for enter data.
            print("Place 'raw_churn.csv' in this folder or add customers manually.")
            return pd.DataFrame()


def save_data(df):
    """Save the DataFrame to CSV with error handling."""
    if df.empty:
        return
    
    os.makedirs('data', exist_ok=True)
    try:
        df.to_csv(DATA_FILE, index=False)
        print("Data saved successfully.")
    except PermissionError:
        print("\nError: Cannot save – file is open in another program (e.g., Excel).")
        print("Close the file and try again.\n")
    except Exception as e:
        print(f"\nError saving data: {e}\n")


# ================================================
# DATA CLEANING FUNCTION
# ================================================

def clean_data(df):
    """Clean and preprocess raw churn data."""
    if df.empty:
        return df

    print("🧹 Cleaning data...")
    df = df.drop(columns=[col for col in ['RowNumber', 'Surname'] if col in df.columns], errors='ignore')
    df = df.dropna()

    df['Gender'] = df['Gender'].map({'Male': 0, 'Female': 1})
    df['Geography'] = df['Geography'].map({'France': 0, 'Spain': 1, 'Germany': 2})

    numeric_cols = ['CreditScore', 'Age', 'Tenure', 'Balance', 'NumOfProducts',
                    'HasCrCard', 'IsActiveMember', 'EstimatedSalary']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    placeholder_cols = ['Risk_Score', 'Risk_Level', 'Score_Breakdown',
                        'Churn_Reason', 'Retention_Suggestion', 'Predicted_Churn']
    for col in placeholder_cols:
        if col not in df.columns:
            df[col] = '' if col != 'Predicted_Churn' else 0

    print(f"Data ready – {len(df)} customers loaded.")
    return df


# ================================================
# CHURN RISK ENGINE
# ================================================

def calculate_risk_score(row):
    """Calculate churn risk score and details for a single customer."""
    score = 0.0
    breakdown = []
    reasons = []
    suggestions = []

    if row['IsActiveMember'] == 0:
        score += 2.5
        breakdown.append("Inactive (+2.5)")
        reasons.append("Not actively using bank services")
        suggestions.append("Send re-engagement offers")

    if row['Geography'] == 2:
        score += 1.8
        breakdown.append("Germany (+1.8)")
        reasons.append("Higher churn in German market")
        suggestions.append("Offer localized benefits")

    if row['CreditScore'] < 650:
        score += 2.0
        breakdown.append(f"Low credit score (+2.0)")
        reasons.append("Low credit score indicates risk")
        suggestions.append("Provide credit guidance")

    if 18 <= row['Age'] <= 35:
        score += 1.2
        breakdown.append("Young adult (+1.2)")
        reasons.append("Young customers often switch banks")
        suggestions.append("Offer rewards and digital features")

    if row['Age'] > 60:
        score -= 1.0
        breakdown.append("Senior (-1.0)")

    if row['Balance'] > 100000 and row['NumOfProducts'] == 1:
        score += 1.5
        breakdown.append("High balance, single product (+1.5)")
        reasons.append("High wealth but low product usage")
        suggestions.append("Suggest premium accounts")

    if row['HasCrCard'] == 0:
        score += 0.8
        breakdown.append("No credit card (+0.8)")
        reasons.append("Missing key product")
        suggestions.append("Promote credit card")

    if row['Gender'] == 1:
        score += 0.6
        breakdown.append("Female (+0.6)")

    primary_reason = reasons[0] if reasons else "Low overall engagement"
    primary_suggestion = suggestions[0] if suggestions else "General loyalty outreach"

    risk_level = "Low" if score < 3.0 else "Medium" if score < 6.0 else "High"

    return (
        round(score, 2),
        " | ".join(breakdown) if breakdown else "No major risk factors",
        risk_level,
        primary_reason,
        primary_suggestion
    )


def apply_churn_rules(df):
    """Apply risk scoring to entire DataFrame."""
    if df.empty:
        return df

    print("Analyzing churn risk...")
    results = df.apply(calculate_risk_score, axis=1)
    df[['Risk_Score', 'Score_Breakdown', 'Risk_Level', 'Churn_Reason', 'Retention_Suggestion']] = results.tolist()
    df['Predicted_Churn'] = (df['Risk_Level'] == 'High').astype(int)
    print("Risk analysis complete.")
    return df


# ================================================
# CUSTOMER OPERATIONS
# ================================================

def add_customer(df):
    """Add a new customer interactively with validation."""
    print("\n=== Add New Customer ===")
    try:
        new_id = int(df['CustomerId'].max() + 1) if not df.empty and 'CustomerId' in df.columns else 15600001
        new = {
            'CustomerId': new_id,
            'CreditScore': int(input("Credit Score (300-850): ")),
            'Geography': input("Geography (France/Spain/Germany): ").strip().title(),
            'Gender': input("Gender (M/F): ").strip().upper(),
            'Age': int(input("Age: ")),
            'Tenure': int(input("Tenure (years): ")),
            'Balance': float(input("Balance: ")),
            'NumOfProducts': int(input("Number of Products (1-4): ")),
            'HasCrCard': int(input("Has Credit Card (1/0): ")),
            'IsActiveMember': int(input("Active Member (1/0): ")),
            'EstimatedSalary': float(input("Estimated Salary: "))
        }

        # Simple validations
        if not (300 <= new['CreditScore'] <= 850):
            print("Invalid credit score.")
            return df
        if new['Geography'] not in ['France', 'Spain', 'Germany']:
            print("Invalid geography.")
            return df
        if new['Gender'] not in ['M', 'F','Male','Female']:
            print("Invalid gender.")
            return df
        if not (18 <= new['Age'] <= 100) or new['Tenure'] < 0 or new['Tenure'] > new['Age']:
            print("Invalid age or tenure.")
            return df
        if not (1 <= new['NumOfProducts'] <= 4):
            print("Invalid number of products.")
            return df
        if new['Balance'] < 0 or new['EstimatedSalary'] < 0:
            print("Financial values cannot be negative.")
            return df

        new['Geography'] = {'France': 0, 'Spain': 1, 'Germany': 2}[new['Geography']]
        new['Gender'] = 0 if new['Gender'] == 'M' else 1

        df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
        print("Customer added successfully.")

        df = apply_churn_rules(df)
        latest = df.iloc[-1]
        print("\nChurn Prediction:")
        print(f"Risk Level: {latest['Risk_Level']}")
        print(f"Risk Score: {latest['Risk_Score']}")
        print(f"Reason: {latest['Churn_Reason']}")
        print(f"Suggestion: {latest['Retention_Suggestion']}")

    except ValueError:
        print("Invalid input – please use numbers where required.")
    except Exception as e:
        print(f"Error: {e}")

    return df


def delete_customer(df):
    """Delete a customer by ID or index."""
    if df.empty:
        print("\nNo customers to delete.")
        return df

    df = apply_churn_rules(df)
    print("\n=== Delete Customer ===")
    print("1. By Customer ID")
    print("2. View top 20 and delete by index")
    method = input("\nChoose (1 or 2): ").strip()

    geo_map = {0: 'France', 1: 'Spain', 2: 'Germany'}

    if method == '1':
        try:
            cust_id = int(input("Enter Customer ID: "))
            if cust_id not in df['CustomerId'].values:
                print("Customer not found.")
                return df
            cust = df[df['CustomerId'] == cust_id].iloc[0]
            print(f"\nDeleting: ID {cust_id} | Age {cust['Age']} | {geo_map.get(cust['Geography'])} | Risk: {cust['Risk_Level']}")
            if input("Confirm? (yes/no): ").strip().lower() in ['yes', 'y']:
                df = df[df['CustomerId'] != cust_id].reset_index(drop=True)
                print("Customer deleted.")
        except:
            print("Invalid input.")

    elif method == '2':
        display = df[['CustomerId', 'Age', 'Geography', 'CreditScore', 'Balance', 'Risk_Level']].head(20).copy()
        display['Geography'] = display['Geography'].map(geo_map)
        print("\nTop 20 customers:")
        print(display.to_string(index=True))
        try:
            idx = int(input("\nEnter row index (0-19): "))
            if 0 <= idx < len(display):
                cust_id = display.iloc[idx]['CustomerId']
                if input(f"Delete ID {cust_id}? (yes/no): ").lower() in ['yes', 'y']:
                    df = df[df['CustomerId'] != cust_id].reset_index(drop=True)
                    print("Deleted.")
        except:
            print("Invalid input.")

    return df


# ================================================
# VIEWING FUNCTIONS
# ================================================

def view_risk_level(df, level_name, level_value):
    """Display customers filtered by risk level."""
    df = apply_churn_rules(df)
    filtered = df[df['Risk_Level'] == level_value]
    if filtered.empty:
        print(f"No {level_name.lower()}-risk customers.")
        return

    total = len(filtered)
    n = input(f"Total: {total}. How many to view? {"\n"} (Press Enter to view all customers): ").strip()
    n = int(n) if n else total
    n = min(n, total)

    print(f"\n{level_name.upper()} RISK CUSTOMERS (showing {n}):")
    for _, cust in filtered.head(n).iterrows():
        geo = {0: 'France', 1: 'Spain', 2: 'Germany'}.get(cust['Geography'], 'Unknown')
        print(f"ID: {cust['CustomerId']} | Age: {cust['Age']} | {geo} | Score: {cust['Risk_Score']}")
        print(f"   Reason: {cust['Churn_Reason']}")
        print(f"   Suggestion: {cust['Retention_Suggestion']}\n")


def view_customers_by_geography(df):
    """Display customers filtered by country."""
    df = apply_churn_rules(df)
    print("\nView by Geography:")
    print("1. France")
    print("2. Spain")
    print("3. Germany")
    choice = input("Choose (1-3): ").strip()

    mapping = {'1': (0, 'France'), '2': (1, 'Spain'), '3': (2, 'Germany')}
    if choice not in mapping:
        print("Invalid choice.")
        return
    code, name = mapping[choice]

    filtered = df[df['Geography'] == code]
    if filtered.empty:
        print(f"No customers in {name}.")
        return

    total = len(filtered)
    n = input(f"Total: {total}. How many to view? {"\n"}(Press Enter to view all customer): ").strip()
    n = int(n) if n else total
    n = min(n, total)

    print(f"\nCustomers from {name} (showing {n}):")
    for _, cust in filtered.head(n).iterrows():
        print(f"ID: {cust['CustomerId']} | Age: {cust['Age']} | Risk: {cust['Risk_Level']} | Score: {cust['Risk_Score']}")
        print(f"   Reason: {cust['Churn_Reason']}")
        print(f"   Suggestion: {cust['Retention_Suggestion']}\n")


def search_customer_by_id(df):
    """Search and display full details of a customer by ID."""
    if df.empty:
        print("\nNo data loaded.")
        return

    df = apply_churn_rules(df)
    try:
        cust_id = int(input("\nEnter Customer ID: "))
    except:
        print("Invalid input.")
        return

    cust = df[df['CustomerId'] == cust_id]
    if cust.empty:
        print("Customer not found.")
        return

    c = cust.iloc[0]
    geo = {0: 'France', 1: 'Spain', 2: 'Germany'}.get(c['Geography'], 'Unknown')
    gender = {0: 'Male', 1: 'Female'}.get(c['Gender'], 'Unknown')

    print("\n" + "-"*50)
    print("CUSTOMER DETAILS")
    print("-"*50)
    print(f"ID             : {c['CustomerId']}")
    print(f"Geography      : {geo}")
    print(f"Gender         : {gender}")
    print(f"Age            : {c['Age']}")
    print(f"Tenure         : {c['Tenure']} years")
    print(f"Credit Score   : {c['CreditScore']}")
    print(f"Balance        : €{c['Balance']:,.2f}")
    print(f"Products       : {c['NumOfProducts']}")
    print(f"Credit Card    : {'Yes' if c['HasCrCard'] else 'No'}")
    print(f"Active         : {'Yes' if c['IsActiveMember'] else 'No'}")
    print(f"Salary         : €{c['EstimatedSalary']:,.2f}")
    print("-"*50)
    print(f"Risk Score     : {c['Risk_Score']}")
    print(f"Risk Level     : {c['Risk_Level']}")
    print(f"Reason         : {c['Churn_Reason']}")
    print(f"Suggestion     : {c['Retention_Suggestion']}")
    print("-"*50)


# ================================================
# MAIN PROGRAM LOOP
# ================================================

def main():
    """Main menu and program loop."""
    df = load_data()
    if not df.empty:
        df = apply_churn_rules(df)
        save_data(df)
        print(f"System ready – {len(df)} customers loaded.\n")

    while True:
        print("\n" + "="*50)
        print("\nBANK CUSTOMER CHURN SYSTEM")
        print("\n" + "="*50)
        print("1. 📋 View All Customers")
        print("2. 🔍 Search Customer by ID")
        print("3. 🚨 High-Risk Customers")
        print("4. ⚡ Medium-Risk Customers")
        print("5. ✅ Low-Risk Customers")
        print("6. 🌍 View by Geography")
        print("7. ➕ Add Customer")
        print("8. 🗑️  Delete Customer")
        print("9. 💾 Save & Exit")
        print("="*50)

        choice = input("Choose option: ").strip()

        if choice == '1':
            if df.empty:
                print("No data.")
                continue
            n = input("How many to show? (Enter=20): ").strip() or '20'
            n = int(n)
            display = df[['CustomerId', 'Age', 'Geography', 'CreditScore', 'Balance', 'Risk_Level']].head(n).copy()
            display['Geography'] = display['Geography'].map({0:'France', 1:'Spain', 2:'Germany'})
            print(display.to_string(index=False))

        elif choice == '2':
            search_customer_by_id(df)

        elif choice == '3':
            view_risk_level(df, "High", "High")
        elif choice == '4':
            view_risk_level(df, "Medium", "Medium")
        elif choice == '5':
            view_risk_level(df, "Low", "Low")

        elif choice == '6':
            view_customers_by_geography(df)

        elif choice == '7':
            df = add_customer(df)
            save_data(df)

        elif choice == '8':
            df = delete_customer(df)
            save_data(df)

        elif choice == '9':
            save_data(df)
            print("\n👋Goodbye!")
            break

        else:
            print("❌ Invalid option.")


if __name__ == "__main__":
    main()