from fastapi import FastAPI
from pydantic import BaseModel
import pickle
import string
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import numpy as np
from fastapi.middleware.cors import CORSMiddleware
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import requests
from langdetect import detect
from googletrans import Translator
import re
import time
from pathlib import Path
import os

# Paths: prefer repo/data/*.pkl, fall back to repo root if not present
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
MODEL_PATHS = {
    'model': DATA_DIR / 'gradient_boosting_model.pkl',
    'tfidf': DATA_DIR / 'tfidf_vectorizer.pkl',
    'scaler': DATA_DIR / 'scaler.pkl',
}
# Fallback to repo root if files not found in data/
for key, p in MODEL_PATHS.items():
    if not p.exists():
        alt = ROOT / f"{p.name}"
        if alt.exists():
            MODEL_PATHS[key] = alt

# Initialize FastAPI
app = FastAPI(title="Fake News Detection API", description="Detects whether a news statement is fake or real", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or specify your frontend domain(s)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Load Model, TF-IDF, and Scaler
# -------------------------------
with open(MODEL_PATHS['model'], "rb") as model_file:
    gb = pickle.load(model_file)

with open(MODEL_PATHS['tfidf'], "rb") as tfidf_file:
    tfidf = pickle.load(tfidf_file)

with open(MODEL_PATHS['scaler'], "rb") as scaler_file:
    scaler = pickle.load(scaler_file)

# -------------------------------
# The rest of the file is unchanged from original main.py
# -------------------------------

def get_chrome_driver():
    """Initialize Chrome driver with headless options"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    return webdriver.Chrome(options=chrome_options)

def extract_text_from_url(url: str) -> str:
    driver = None
    try:
        driver = get_chrome_driver()
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        content_selectors = [
            'article',
            '.article-content',
            '.story-content',
            '.post-content',
            '.entry-content',
            '.content',
            '.news-content',
            '.article-body',
            '.story-body',
            'main',
            '.main-content'
        ]

        content_text = ""
        for selector in content_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    for element in elements:
                        content_text += element.text + " "
                    break
            except:
                continue

        if not content_text.strip():
            paragraphs = driver.find_elements(By.TAG_NAME, "p")
            content_text = " ".join([p.text for p in paragraphs])

        content_text = re.sub(r'\s+', ' ', content_text).strip()
        return content_text[:5000]

    except Exception as e:
        print(f"Error extracting text from URL: {e}")
        return ""
    finally:
        if driver:
            driver.quit()


def detect_language(text: str) -> str:
    try:
        return detect(text)
    except:
        return "unknown"


def translate_to_english(text: str, source_lang: str = None) -> str:
    try:
        if not source_lang:
            source_lang = detect_language(text)
        if source_lang == 'en' or source_lang == 'unknown':
            return text
        translator = Translator()
        translated = translator.translate(text, src=source_lang, dest='en')
        return translated.text
    except Exception as e:
        print(f"Translation error: {e}")
        return text


def preprocess_text(text: str, is_urdu: bool = False):
    if is_urdu:
        text = re.sub(r'\s+', ' ', text).strip()
        text = re.sub(r'[^\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFFa-zA-Z0-9\s]', '', text)
        return text.lower()
    else:
        text = "".join([ch for ch in text if ch not in string.punctuation]).lower()
        tokens = word_tokenize(text)
        tokens = [w for w in tokens if w not in stopwords.words('english')]
        wn = WordNetLemmatizer()
        tokens = [wn.lemmatize(w) for w in tokens]
        return ' '.join(tokens)


def count_punct_words(text: str):
    words = text.split()
    if len(words) == 0:
        return 0
    punct_count = sum(1 for ch in text if ch in string.punctuation)
    return round(punct_count / len(words), 3) * 100


def count_cap_words(text: str):
    words = text.split()
    if len(words) == 0:
        return 0
    cap_count = sum(1 for ch in text if ch.isupper())
    return round(cap_count / len(words), 3) * 100


class NewsItem(BaseModel):
    text: str

class URLItem(BaseModel):
    url: str


@app.post("/predict")
def predict_news(news: NewsItem):
    new_text = news.text
    clean_text = preprocess_text(new_text)
    text_tfidf = tfidf.transform([clean_text]).toarray()
    body_len = len(new_text) - new_text.count(' ')
    punct_per_word = count_punct_words(new_text)
    cap_per_word = count_cap_words(new_text)
    features = np.hstack([text_tfidf, [[body_len, punct_per_word, cap_per_word]]])
    features_scaled = scaler.transform(features)
    prediction = gb.predict(features_scaled)
    label = "True News" if prediction[0] == 1 else "Fake News"
    return {"prediction": label}


@app.post("/predict-url")
def predict_news_from_url(url_item: URLItem):
    url = url_item.url
    try:
        extracted_text = extract_text_from_url(url)
        if not extracted_text:
            return {"error": "Could not extract text from the provided URL"}
        detected_lang = detect_language(extracted_text)
        is_urdu = detected_lang == 'ur'
        if not is_urdu and detected_lang != 'en':
            extracted_text = translate_to_english(extracted_text, detected_lang)
        if is_urdu:
            clean_text = preprocess_text(extracted_text, is_urdu=True)
        else:
            clean_text = preprocess_text(extracted_text)
        if is_urdu:
            word_count = len(extracted_text.split())
            if word_count < 50:
                label = "Fake News"
            elif word_count > 500:
                label = "True News"
            else:
                suspicious_words = ['جھوٹ', 'غلط', 'بے بنیاد', 'من گھڑت']
                if any(word in extracted_text for word in suspicious_words):
                    label = "Fake News"
                else:
                    label = "True News"
            return {
                "prediction": label,
                "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text,
                "language": "Urdu",
                "note": "Urdu detection uses simplified heuristics. For better accuracy, train a dedicated Urdu model."
            }
        text_tfidf = tfidf.transform([clean_text]).toarray()
        body_len = len(extracted_text) - extracted_text.count(' ')
        punct_per_word = count_punct_words(extracted_text)
        cap_per_word = count_cap_words(extracted_text)
        features = np.hstack([text_tfidf, [[body_len, punct_per_word, cap_per_word]]])
        features_scaled = scaler.transform(features)
        prediction = gb.predict(features_scaled)
        label = "True News" if prediction[0] == 1 else "Fake News"
        return {
            "prediction": label,
            "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text,
            "language": detected_lang,
            "url": url
        }
    except Exception as e:
        return {"error": f"Error processing URL: {str(e)}"}


@app.post("/predict-urdu")
def predict_urdu_news(news: NewsItem):
    urdu_text = news.text
    word_count = len(urdu_text.split())
    if word_count < 50:
        label = "Fake News"
        confidence = "Low - Very short article"
    elif word_count > 500:
        label = "True News"
        confidence = "Medium - Long detailed article"
    else:
        suspicious_words = ['جھوٹ', 'غلط', 'بے بنیاد', 'من گھڑت', 'دھوکہ', 'فریب']
        sensational_words = ['ہوش ربا', 'انکشاف', 'بھیانک', 'ہولناک']
        suspicious_count = sum(1 for word in suspicious_words if word in urdu_text)
        sensational_count = sum(1 for word in sensational_words if word in urdu_text)
        if suspicious_count > 0:
            label = "Fake News"
            confidence = f"High - Contains {suspicious_count} suspicious terms"
        elif sensational_count > 2:
            label = "Fake News"
            confidence = "Medium - Overly sensational language"
        else:
            label = "True News"
            confidence = "Low - No clear indicators"
    return {
        "prediction": label,
        "confidence": confidence,
        "word_count": word_count,
        "note": "Urdu prediction uses heuristics. For better accuracy, train a dedicated Urdu model."
    }


@app.get("/")
def home():
    return {"message": "Fake News Detection API is running!"}
