# News Detection Project

A comprehensive fake news detection system that supports both URL analysis and direct text input, with multi-language support including English and Urdu.

## Features

### 🔗 URL Analysis
- **Selenium Web Scraping**: Automatically extracts content from news URLs
- **Smart Content Detection**: Uses multiple CSS selectors to find article content
- **Language Detection**: Automatically detects the language of the content
- **Translation Support**: Translates non-English content to English for better model accuracy

### 📝 Text Analysis
- **Direct Text Input**: Paste or type news text directly
- **Multi-language Support**: 
  - **English**: Full ML model prediction with TF-IDF vectorization
  - **Urdu**: Heuristic-based detection with suspicious word patterns
- **Real-time Processing**: Fast prediction with detailed results

### 🌐 Multi-language Support
- **English News**: Uses trained gradient boosting model with high accuracy
- **Urdu News**: Implements heuristic-based detection with:
  - Word count analysis
  - Suspicious word detection (جھوٹ, غلط, بے بنیاد, من گھڑت, etc.)
  - Sensational language detection

### 🎨 Modern UI
- **React Frontend**: Clean, responsive interface
- **Mode Switching**: Toggle between URL and text input modes
- **Language Selection**: Choose between English and Urdu for text analysis
- **Detailed Results**: Shows prediction, confidence, extracted text, and metadata

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- Google Chrome browser
- ChromeDriver

### Quick Setup
1. Clone the repository
2. Run the setup script:
   ```bash
   python setup.py
   ```

### Manual Installation

#### Python Dependencies
```bash
pip install -r requirements.txt
```

#### Node.js Dependencies
```bash
cd client
npm install
```

#### NLTK Data
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
```

#### ChromeDriver Setup
1. Download ChromeDriver from [https://chromedriver.chromium.org/](https://chromedriver.chromium.org/)
2. Add to PATH or place in project directory

## Usage

### Starting the Application

1. **Start the Python API**:
   ```bash
   python main.py
   ```
   The API will be available at `http://127.0.0.1:8000`

2. **Build the React Extension**:
   ```bash
   cd client
   npm run build
   ```

3. **Load Extension in Browser**:
   - Open Chrome/Edge
   - Go to Extensions (`chrome://extensions/`)
   - Enable "Developer mode"
   - Click "Load unpacked"
   - Select the `dist` folder from client

### Using the Application

#### URL Analysis
1. Click "Check URL" mode
2. Paste a news article URL
3. Click "Check URL"
4. View results including:
   - Prediction (True/Fake News)
   - Extracted text preview
   - Detected language
   - Source URL

#### Text Analysis
1. Click "Check Text" mode
2. Select language (English/Urdu)
3. Paste or type news text
4. Click "Check Text"
5. View detailed results

## API Endpoints

### `/predict`
- **Method**: POST
- **Body**: `{"text": "news text here"}`
- **Description**: Predicts fake news for English text using ML model

### `/predict-url`
- **Method**: POST
- **Body**: `{"url": "https://example.com/news"}`
- **Description**: Extracts content from URL and predicts fake news

### `/predict-urdu`
- **Method**: POST
- **Body**: `{"text": "اردو خبر کا متن"}`
- **Description**: Predicts fake news for Urdu text using heuristics

## Technical Details

### English News Detection
- **Model**: Gradient Boosting Classifier
- **Features**: TF-IDF vectorization + text statistics
- **Preprocessing**: Tokenization, stopword removal, lemmatization
- **Accuracy**: Trained on labeled dataset

### Urdu News Detection
- **Method**: Heuristic-based approach
- **Features**:
  - Word count analysis
  - Suspicious word patterns
  - Sensational language detection
- **Limitation**: For production use, train a dedicated Urdu ML model

### Web Scraping
- **Tool**: Selenium WebDriver
- **Selectors**: Multiple CSS selectors for different news sites
- **Fallback**: Paragraph extraction if specific selectors fail
- **Timeout**: 10-second page load timeout

## Project Structure

```
news-detection-project/
├── main.py                 # FastAPI backend (consider moving to `server/`)
├── requirements.txt        # Python dependencies
├── setup.py               # Setup script
├── README.md              # This file
├── gradient_boosting_model.pkl  # Trained ML model
├── tfidf_vectorizer.pkl   # TF-IDF vectorizer
├── scaler.pkl             # Feature scaler
├── News_dataset/          # Training data (consider moving to `data/`)
│   ├── Fake.csv
│   └── True.csv
└── client/                 # Frontend extension (moved from `React App`)
    ├── src/
    │   └── popup/
    │       ├── App.tsx    # Main React component
    │       └── styles.css # Styling
    ├── package.json
    └── dist/              # Built extension
```

## Limitations & Future Improvements

### Current Limitations
1. **Urdu Detection**: Uses heuristics instead of trained model
2. **Web Scraping**: May not work with all news sites (anti-bot measures)
3. **Translation**: Relies on Google Translate API (rate limits)

### Future Improvements
1. **Train Urdu Model**: Collect Urdu dataset and train dedicated model
2. **Enhanced Scraping**: Add more robust scraping with anti-detection measures
3. **Real-time Updates**: Add news source credibility database
4. **Mobile Support**: Create mobile app version
5. **Batch Processing**: Support multiple URLs at once

## Troubleshooting

### Common Issues

1. **ChromeDriver Error**:
   - Ensure ChromeDriver matches your Chrome version
   - Add ChromeDriver to PATH

2. **CORS Error**:
   - API runs on `http://127.0.0.1:8000`
   - Ensure CORS middleware is enabled

3. **Translation Errors**:
   - Check internet connection
   - Google Translate may have rate limits

4. **Scraping Failures**:
   - Some sites block automated access
   - Try different news URLs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source. Please check the license file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Create an issue on GitHub

