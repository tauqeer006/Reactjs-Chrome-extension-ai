import React, { useCallback, useMemo, useState } from 'react';

const DEFAULT_API_URL = 'http://127.0.0.1:8000';

interface PredictionResult {
	prediction: string;
	extracted_text?: string;
	language?: string;
	url?: string;
	confidence?: string;
	word_count?: number;
	note?: string;
}

export const App: React.FC = () => {
	const [inputText, setInputText] = useState('');
	const [inputUrl, setInputUrl] = useState('');
	const [prediction, setPrediction] = useState<PredictionResult | null>(null);
	const [isLoading, setIsLoading] = useState(false);
	const [error, setError] = useState<string | null>(null);
	const [inputMode, setInputMode] = useState<'text' | 'url'>('url');
	const [language, setLanguage] = useState<'english' | 'urdu'>('english');

	const handleTextSubmit = useCallback(async () => {
		setIsLoading(true);
		setError(null);
		setPrediction(null);
		
		try {
			let endpoint = '';
			let body = {};
			
			if (language === 'urdu') {
				endpoint = `${DEFAULT_API_URL}/predict-urdu`;
				body = { text: inputText };
			} else {
				endpoint = `${DEFAULT_API_URL}/predict`;
				body = { text: inputText };
			}
			
			const response = await fetch(endpoint, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(body)
			});
			
			if (!response.ok) {
				throw new Error(`Request failed: ${response.status}`);
			}
			
			const data = await response.json();
			setPrediction(data);
		} catch (err: unknown) {
			const message = err instanceof Error ? err.message : 'Unknown error';
			setError(message);
		} finally {
			setIsLoading(false);
		}
	}, [inputText, language]);

	const handleUrlSubmit = useCallback(async () => {
		setIsLoading(true);
		setError(null);
		setPrediction(null);
		
		try {
			const response = await fetch(`${DEFAULT_API_URL}/predict-url`, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ url: inputUrl })
			});
			
			if (!response.ok) {
				throw new Error(`Request failed: ${response.status}`);
			}
			
			const data = await response.json();
			setPrediction(data);
		} catch (err: unknown) {
			const message = err instanceof Error ? err.message : 'Unknown error';
			setError(message);
		} finally {
			setIsLoading(false);
		}
	}, [inputUrl]);

	const handleSubmit = useCallback(() => {
		if (inputMode === 'text') {
			handleTextSubmit();
		} else {
			handleUrlSubmit();
		}
	}, [inputMode, handleTextSubmit, handleUrlSubmit]);

	const isInputValid = useMemo(() => {
		if (inputMode === 'text') {
			return inputText.trim().length > 0;
		} else {
			return inputUrl.trim().length > 0 && inputUrl.includes('.');
		}
	}, [inputMode, inputText, inputUrl]);

	return (
		<div className="container">
			<h1 className="title">Fake News Detector</h1>
			
			{/* Input Mode Selection */}
			<div className="mode-selector">
				<button 
					className={`mode-button ${inputMode === 'url' ? 'active' : ''}`}
					onClick={() => setInputMode('url')}
				>
					Check URL
				</button>
				<button 
					className={`mode-button ${inputMode === 'text' ? 'active' : ''}`}
					onClick={() => setInputMode('text')}
				>
					Check Text
				</button>
			</div>

			{/* Language Selection (for text mode) */}
			{inputMode === 'text' && (
				<div className="language-selector">
					<label>
						<input
							type="radio"
							value="english"
							checked={language === 'english'}
							onChange={(e) => setLanguage(e.target.value as 'english' | 'urdu')}
						/>
						English
					</label>
					<label>
						<input
							type="radio"
							value="urdu"
							checked={language === 'urdu'}
							onChange={(e) => setLanguage(e.target.value as 'english' | 'urdu')}
						/>
						Urdu (اردو)
					</label>
				</div>
			)}

			{/* Input Fields */}
			{inputMode === 'text' ? (
				<textarea
					className="input"
					placeholder={`Paste or type news text in ${language}...`}
					value={inputText}
					onChange={(e) => setInputText(e.target.value)}
					rows={6}
				/>
			) : (
				<input
					className="input"
					type="url"
					placeholder="Enter news article URL..."
					value={inputUrl}
					onChange={(e) => setInputUrl(e.target.value)}
				/>
			)}

			<button 
				className="button" 
				onClick={handleSubmit} 
				disabled={!isInputValid || isLoading}
			>
				{isLoading ? 'Checking…' : `Check ${inputMode === 'url' ? 'URL' : 'Text'}`}
			</button>

			{/* Results */}
			{prediction && (
				<div className="result">
					<div className="prediction">
						<span className="label">Prediction:</span> 
						<span className={`prediction-value ${prediction.prediction === 'True News' ? 'true' : 'false'}`}>
							{prediction.prediction}
						</span>
					</div>
					
					{prediction.language && (
						<div className="language-info">
							<span className="label">Language:</span> {prediction.language}
						</div>
					)}
					
					{prediction.confidence && (
						<div className="confidence">
							<span className="label">Confidence:</span> {prediction.confidence}
						</div>
					)}
					
					{prediction.word_count && (
						<div className="word-count">
							<span className="label">Word Count:</span> {prediction.word_count}
						</div>
					)}
					
					{prediction.extracted_text && (
						<div className="extracted-text">
							<span className="label">Extracted Text:</span>
							<div className="text-preview">{prediction.extracted_text}</div>
						</div>
					)}
					
					{prediction.url && (
						<div className="source-url">
							<span className="label">Source URL:</span>
							<a href={prediction.url} target="_blank" rel="noopener noreferrer">
								{prediction.url}
							</a>
						</div>
					)}
					
					{prediction.note && (
						<div className="note">
							<span className="label">Note:</span> {prediction.note}
						</div>
					)}
				</div>
			)}

			{error && (
				<div className="error">{error}</div>
			)}

			<p className="hint">
				Ensure your API is running at <code>http://127.0.0.1:8000/</code> and allows CORS.
			</p>
		</div>
	);
};




