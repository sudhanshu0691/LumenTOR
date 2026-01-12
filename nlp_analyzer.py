"""
NLP-based Crime Detection System
Analyzes text content to detect illegal activities
"""

import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import pickle
import os
from typing import Dict, List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download NLTK data if not present
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

class CrimeDetector:
    """NLP-based crime detection system"""
    
    def __init__(self):
        self.categories = ['drugs', 'weapons', 'fraud', 'normal']
        self.keywords = self._load_keywords()
        self.model = None
        self.vectorizer = None
        self._train_model()
    
    def _load_keywords(self) -> Dict[str, List[str]]:
        """Load crime-specific keywords"""
        return {
            'drugs': [
                'cocaine', 'heroin', 'marijuana', 'cannabis', 'meth', 'amphetamine',
                'mdma', 'ecstasy', 'lsd', 'opioid', 'fentanyl', 'dealer', 'supplier',
                'buy', 'sell', 'ship', 'delivery', 'pound', 'ounce', 'gram', 'kg'
            ],
            'weapons': [
                'gun', 'rifle', 'pistol', 'ammunition', 'ammo', 'firearm', 'weapon',
                'knife', 'blade', 'explosive', 'bomb', 'grenade', 'silencer', 'suppressor',
                'buy', 'sell', 'ship', 'delivery', 'caliber', 'bullet'
            ],
            'fraud': [
                'credit card', 'identity theft', 'phishing', 'scam', 'fake', 'counterfeit',
                'stolen', 'hack', 'breach', 'data leak', 'password', 'account', 'bank',
                'paypal', 'bitcoin', 'crypto', 'wallet', 'steal', 'fraud', 'illegal'
            ]
        }
    
    def _create_training_data(self) -> Tuple[List[str], List[str]]:
        """Create synthetic training data based on keywords"""
        texts = []
        labels = []
        
        # Generate training samples for each category
        for category, keywords in self.keywords.items():
            # Create multiple variations
            for i in range(50):
                sample = f"Looking to buy {keywords[0]} and {keywords[1]}. Contact for details."
                texts.append(sample)
                labels.append(category)
        
        # Normal content samples
        normal_samples = [
            "This is a regular website with normal content.",
            "Welcome to our blog about technology and innovation.",
            "Read our latest articles on cybersecurity and privacy.",
            "Contact us for more information about our services.",
            "We provide legitimate business solutions."
        ] * 20
        
        texts.extend(normal_samples)
        labels.extend(['normal'] * len(normal_samples))
        
        return texts, labels
    
    def _train_model(self):
        """Train the crime detection model"""
        logger.info("Training crime detection model...")
        
        texts, labels = self._create_training_data()
        
        # Create pipeline with TF-IDF and Naive Bayes
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english')),
            ('classifier', MultinomialNB())
        ])
        
        self.model.fit(texts, labels)
        logger.info("Model training completed")
    
    def _keyword_detection(self, text: str) -> Dict[str, float]:
        """Keyword-based detection with scoring"""
        text_lower = text.lower()
        scores = {category: 0.0 for category in self.categories}
        
        for category, keywords in self.keywords.items():
            matches = sum(1 for keyword in keywords if keyword in text_lower)
            # Normalize score (0-1 range)
            scores[category] = min(matches / len(keywords), 1.0)
        
        # Normal content if no keywords found
        if sum(scores.values()) == 0:
            scores['normal'] = 1.0
        
        return scores
    
    def _ml_detection(self, text: str) -> Tuple[str, float]:
        """ML-based detection"""
        if not self.model:
            return 'normal', 0.5
        
        try:
            # Get prediction
            prediction = self.model.predict([text])[0]
            
            # Get probability scores
            probabilities = self.model.predict_proba([text])[0]
            category_idx = self.model.classes_.tolist().index(prediction)
            confidence = probabilities[category_idx]
            
            return prediction, float(confidence)
        except Exception as e:
            logger.error(f"ML detection error: {str(e)}")
            return 'normal', 0.5
    
    def analyze(self, text: str) -> Dict:
        """
        Analyze text and detect crimes
        
        Args:
            text: Text content to analyze
            
        Returns:
            Dictionary with detection results
        """
        if not text or len(text.strip()) < 10:
            return {
                'category': 'normal',
                'confidence_score': 0.0,
                'method': 'insufficient_text'
            }
        
        # Combine keyword and ML detection
        keyword_scores = self._keyword_detection(text)
        ml_category, ml_confidence = self._ml_detection(text)
        
        # Weighted combination (70% ML, 30% keywords)
        final_scores = {}
        for category in self.categories:
            keyword_score = keyword_scores.get(category, 0.0)
            ml_score = 0.7 if ml_category == category else 0.0
            final_scores[category] = (ml_score * ml_confidence) + (keyword_score * 0.3)
        
        # Get best category
        best_category = max(final_scores, key=final_scores.get)
        confidence = final_scores[best_category]
        
        # Extract relevant text snippets
        detected_text = self._extract_relevant_snippets(text, best_category)
        
        return {
            'category': best_category,
            'confidence_score': min(confidence, 1.0),
            'detected_text': detected_text,
            'all_scores': final_scores,
            'method': 'hybrid'
        }
    
    def _extract_relevant_snippets(self, text: str, category: str, max_length: int = 500) -> str:
        """Extract relevant text snippets for detected category"""
        keywords = self.keywords.get(category, [])
        sentences = re.split(r'[.!?]+', text)
        
        relevant_sentences = []
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in keywords):
                relevant_sentences.append(sentence.strip())
        
        if relevant_sentences:
            snippet = ' '.join(relevant_sentences[:3])  # Top 3 relevant sentences
            return snippet[:max_length]
        
        return text[:max_length]

# Global instance
crime_detector = CrimeDetector()
