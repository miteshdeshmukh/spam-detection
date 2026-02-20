from unittest import result
from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle
import os
import re
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer
from pymongo import message
from sklearn.feature_extraction.text import CountVectorizer
import nltk
import mysql.connector
from dotenv import load_dotenv
load_dotenv(dotenv_path=".env", verbose=True)

db = mysql.connector.connect(
    host="host.docker.internal",
    user="root",
    password=os.getenv("SQLPASSWORD"),
    database=os.getenv("SQLDATABASE")
)

cursor = db.cursor()

nltk.download('stopwords', quiet=True)

app = Flask(__name__)


model = pickle.load(open(os.path.join(os.path.dirname(__file__), 'notebooks', 'spam_classifier_model.pkl'), 'rb'))


ps = PorterStemmer()
cv = CountVectorizer()
data = pd.read_csv(os.path.join(os.path.dirname(__file__), 'notebooks', 'spamham.csv'))
corpus = []

for msg in data['Message']:
    text = re.sub('[^a-zA-Z]', ' ', msg).lower().split()
    text = [ps.stem(word) for word in text if word not in stopwords.words('english')]
    corpus.append(' '.join(text))

cv.fit(corpus)

def predict_spam(message):
 
    text = re.sub('[^a-zA-Z]', ' ', message).lower().split()
    text = [ps.stem(word) for word in text if word not in stopwords.words('english')]
    processed = ' '.join(text)
    
  
    vectorized = cv.transform([processed]).toarray()
    prediction = model.predict(vectorized)[0]
    confidence = max(model.predict_proba(vectorized)[0]) * 100
    
    return {
        'prediction': 'Spam' if prediction == 1 else 'Ham',
        'confidence': round(confidence, 2)
    }

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        message = request.form.get('message', '').strip()
        if not message:
            return jsonify({'error': 'Please enter a message'}), 400
        
        try:
            result = predict_spam(message)
            sql = "INSERT INTO predictions (message, prediction, confidence) VALUES (%s, %s, %s)"
            values = (message, result['prediction'], result['confidence'])

            cursor.execute(sql, values)
            db.commit()

            return jsonify(result)
        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'error': 'Prediction failed'}), 500
    
    return render_template('index.html')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000,debug=True)
