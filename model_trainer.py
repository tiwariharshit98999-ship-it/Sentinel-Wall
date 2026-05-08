import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split


def train_model():
    # 1. Data Load karein
    try:
        data = pd.read_csv('data/malicious_phrases.csv')
    except FileNotFoundError:
        print("Error: CSV file nahi mili! Pehle data folder mein CSV banayein.")
        return

    # 2. Text ko Numbers mein badalne ke liye TF-IDF (Unique for AI projects)
    # Ye text ke patterns ko samajhta hai
    vectorizer = TfidfVectorizer(min_df=1, stop_words='english')

    X = vectorizer.fit_transform(data['text'])
    y = data['label']

    # 3. Training aur Testing data split karein
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 4. Random Forest Model (Bahut accurate hota hai cybersecurity ke liye)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # 5. Accuracy check karein
    accuracy = model.score(X_test, y_test)
    print(f"Model trained successfully! Accuracy: {accuracy * 100:.2f}%")

    # 6. Model aur Vectorizer ko save karein (Pickle files)
    with open('cyber_ai_model.pkl', 'wb') as f:
        pickle.dump(model, f)

    with open('vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)

    print("Files 'cyber_ai_model.pkl' aur 'vectorizer.pkl' generate ho chuki hain.")


if __name__ == "__main__":
    train_model()