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
with open("gradient_boosting_model.pkl", "rb") as model_file:
    gb = pickle.load(model_file)

with open("tfidf_vectorizer.pkl", "rb") as tfidf_file:
    tfidf = pickle.load(tfidf_file)

with open("scaler.pkl", "rb") as scaler_file:
    scaler = pickle.load(scaler_file)


# -------------------------------
# Initialize Web Scraping and Translation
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
    """Extract main text content from a news URL"""
    driver = None
    try:
        driver = get_chrome_driver()
        driver.get(url)
        
        # Wait for page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Common selectors for news content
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
        
        # If no specific content found, try to get all paragraph text
        if not content_text.strip():
            paragraphs = driver.find_elements(By.TAG_NAME, "p")
            content_text = " ".join([p.text for p in paragraphs])
        
        # Clean up the text
        content_text = re.sub(r'\s+', ' ', content_text).strip()
        
        return content_text[:5000]  # Limit to 5000 characters
        
    except Exception as e:
        print(f"Error extracting text from URL: {e}")
        return ""
    finally:
        if driver:
            driver.quit()

def detect_language(text: str) -> str:
    """Detect the language of the text"""
    try:
        return detect(text)
    except:
        return "unknown"

def translate_to_english(text: str, source_lang: str = None) -> str:
    """Translate text to English if it's not already in English"""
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

# -------------------------------
# Define Helper Functions
# -------------------------------
def preprocess_text(text: str, is_urdu: bool = False):
    """Preprocess text for model prediction"""
    if is_urdu:
        # For Urdu text, we'll use a simpler preprocessing
        # Remove extra whitespace and basic punctuation
        text = re.sub(r'\s+', ' ', text).strip()
        # Remove common punctuation but keep Urdu characters
        text = re.sub(r'[^\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFFa-zA-Z0-9\s]', '', text)
        return text.lower()
    else:
        # Original English preprocessing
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


# -------------------------------
# Define Input Schema
# -------------------------------
class NewsItem(BaseModel):
    text: str

class URLItem(BaseModel):
    url: str

# -------------------------------
# Define API Endpoints
# -------------------------------
@app.post("/predict")
def predict_news(news: NewsItem):
    new_text = news.text

    # Preprocess
    clean_text = preprocess_text(new_text)

    # Vectorize
    text_tfidf = tfidf.transform([clean_text]).toarray()

    # Additional features
    body_len = len(new_text) - new_text.count(' ')
    punct_per_word = count_punct_words(new_text)
    cap_per_word = count_cap_words(new_text)

    # Combine features
    features = np.hstack([text_tfidf, [[body_len, punct_per_word, cap_per_word]]])
    features_scaled = scaler.transform(features)

    # Predict
    prediction = gb.predict(features_scaled)
    label = "True News" if prediction[0] == 1 else "Fake News"

    return {"prediction": label}

@app.post("/predict-url")
def predict_news_from_url(url_item: URLItem):
    url = url_item.url
    
    try:
        # Extract text from URL
        extracted_text = extract_text_from_url(url)
        
        if not extracted_text:
            return {"error": "Could not extract text from the provided URL"}
        
        # Detect language
        detected_lang = detect_language(extracted_text)
        is_urdu = detected_lang == 'ur'
        
        # Translate to English if not English (for better model accuracy)
        if not is_urdu and detected_lang != 'en':
            extracted_text = translate_to_english(extracted_text, detected_lang)
        
        # Preprocess text
        if is_urdu:
            # For Urdu text, use simpler preprocessing
            clean_text = preprocess_text(extracted_text, is_urdu=True)
        else:
            clean_text = preprocess_text(extracted_text)
        
        # For Urdu text, we'll use a simplified approach since the model was trained on English
        if is_urdu:
            # Basic heuristics for Urdu text
            # This is a simplified approach - in production, you'd want a dedicated Urdu model
            word_count = len(extracted_text.split())
            if word_count < 50:
                label = "Fake News"  # Very short articles are often fake
            elif word_count > 500:
                label = "True News"  # Longer articles are more likely to be true
            else:
                # Simple heuristic based on common patterns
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
        
        # Vectorize for English text
        text_tfidf = tfidf.transform([clean_text]).toarray()

        # Additional features
        body_len = len(extracted_text) - extracted_text.count(' ')
        punct_per_word = count_punct_words(extracted_text)
        cap_per_word = count_cap_words(extracted_text)

        # Combine features
        features = np.hstack([text_tfidf, [[body_len, punct_per_word, cap_per_word]]])
        features_scaled = scaler.transform(features)

        # Predict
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
    """Special endpoint for Urdu text prediction"""
    urdu_text = news.text
    
    # Basic heuristics for Urdu text
    word_count = len(urdu_text.split())
    
    if word_count < 50:
        label = "Fake News"
        confidence = "Low - Very short article"
    elif word_count > 500:
        label = "True News"
        confidence = "Medium - Long detailed article"
    else:
        # Check for suspicious patterns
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


# -------------------------------
# Test Route
# -------------------------------
@app.get("/")
def home():
    return {"message": "Fake News Detection API is running!"}
