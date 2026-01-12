"""
Enhanced Computer Vision Analyzer for Image/Video Crime Detection
Uses Google Vision API and Gemini for comprehensive analysis
Detects: Weapons, Drugs, Faces, Illegal Scenes
"""

import os
import requests
from typing import Dict, Optional, List, Tuple
import logging
from PIL import Image
import io
import base64
import json
from datetime import datetime

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class VisionAnalyzer:
    """Enhanced computer vision analyzer using Google Vision API and Gemini"""
    
    def __init__(self):
        self.google_api_key = os.environ.get('GOOGLE_VISION_API_KEY', '')
        self.google_credentials = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', '')
        self.gemini_api_key = os.environ.get('GEMINI_API_KEY', '')
        self.use_google_vision = bool(self.google_api_key or self.google_credentials)
        self.use_gemini = bool(self.gemini_api_key)
        
        # Crime detection keywords
        self.weapon_keywords = [
            'gun', 'firearm', 'rifle', 'pistol', 'weapon', 'knife', 'blade',
            'ammunition', 'ammo', 'bullet', 'explosive', 'bomb', 'grenade',
            'silencer', 'suppressor', 'handgun', 'shotgun', 'revolver'
        ]
        
        self.drug_keywords = [
            'drug', 'cannabis', 'marijuana', 'cocaine', 'heroin', 'methamphetamine',
            'amphetamine', 'opioid', 'fentanyl', 'mdma', 'ecstasy', 'lsd',
            'pills', 'tablets', 'syringe', 'needle', 'paraphernalia'
        ]
        
        logger.info(f"Vision Analyzer initialized - Google Vision: {self.use_google_vision}, Gemini: {self.use_gemini}")
    
    def _download_image(self, image_url: str) -> Optional[bytes]:
        """Download image from URL"""
        try:
            response = requests.get(image_url, timeout=15, stream=True)
            if response.status_code == 200:
                return response.content
            logger.warning(f"Failed to download image: HTTP {response.status_code}")
            return None
        except Exception as e:
            logger.error(f"Error downloading image {image_url}: {str(e)}")
            return None
    
    def _image_to_base64(self, image_data: bytes) -> str:
        """Convert image to base64"""
        return base64.b64encode(image_data).decode('utf-8')
    
    def _analyze_with_google_vision_api(self, image_data: bytes) -> Optional[Dict]:
        """Analyze image using Google Vision REST API"""
        if not self.google_api_key:
            return None
        
        try:
            # Prepare image for API
            base64_image = self._image_to_base64(image_data)
            
            # Build request for multiple feature types
            url = f"https://vision.googleapis.com/v1/images:annotate?key={self.google_api_key}"
            
            request_body = {
                "requests": [{
                    "image": {
                        "content": base64_image
                    },
                    "features": [
                        {"type": "FACE_DETECTION", "maxResults": 10},
                        {"type": "OBJECT_LOCALIZATION", "maxResults": 20},
                        {"type": "LABEL_DETECTION", "maxResults": 20},
                        {"type": "SAFE_SEARCH_DETECTION"},
                        {"type": "TEXT_DETECTION"}
                    ]
                }]
            }
            
            response = requests.post(url, json=request_body, timeout=30)
            
            if response.status_code != 200:
                logger.error(f"Google Vision API error: {response.status_code} - {response.text}")
                return None
            
            result = response.json()
            if 'responses' not in result or not result['responses']:
                return None
            
            response_data = result['responses'][0]
            
            # Extract face detections
            faces = []
            if 'faceAnnotations' in response_data:
                for face in response_data['faceAnnotations']:
                    faces.append({
                        'detection_confidence': face.get('detectionConfidence', 0.0),
                        'joy_likelihood': face.get('joyLikelihood', 'UNKNOWN'),
                        'sorrow_likelihood': face.get('sorrowLikelihood', 'UNKNOWN'),
                        'anger_likelihood': face.get('angerLikelihood', 'UNKNOWN'),
                        'surprise_likelihood': face.get('surpriseLikelihood', 'UNKNOWN'),
                        'bounding_poly': self._extract_bounding_poly(face.get('boundingPoly', {}))
                    })
            
            # Extract object detections with bounding boxes
            objects = []
            if 'localizedObjectAnnotations' in response_data:
                for obj in response_data['localizedObjectAnnotations']:
                    objects.append({
                        'name': obj.get('name', ''),
                        'score': obj.get('score', 0.0),
                        'bounding_poly': self._extract_bounding_poly(obj.get('boundingPoly', {}))
                    })
            
            # Extract labels
            labels = []
            if 'labelAnnotations' in response_data:
                for label in response_data['labelAnnotations']:
                    labels.append({
                        'description': label.get('description', ''),
                        'score': label.get('score', 0.0)
                    })
            
            # Safe search detection
            safe_search = response_data.get('safeSearchAnnotation', {})
            
            # Analyze for crimes
            analysis_result = self._classify_crimes(objects, labels, safe_search, faces)
            
            return {
                'category': analysis_result['category'],
                'confidence_score': analysis_result['confidence'],
                'detected_objects': objects,
                'labels': labels,
                'faces': faces,
                'safe_search': safe_search,
                'bounding_boxes': self._extract_all_bounding_boxes(objects, faces),
                'method': 'google_vision_api',
                'metadata': {
                    'object_count': len(objects),
                    'face_count': len(faces),
                    'label_count': len(labels),
                    'analysis_timestamp': datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Google Vision API error: {str(e)}", exc_info=True)
            return None
    
    def _analyze_with_google_cloud_vision(self, image_data: bytes) -> Optional[Dict]:
        """Analyze image using Google Cloud Vision client library"""
        if not self.google_credentials:
            return None
        
        try:
            from google.cloud import vision
            
            client = vision.ImageAnnotatorClient()
            image = vision.Image(content=image_data)
            
            # Perform comprehensive analysis
            response = client.annotate_image({
                'image': image,
                'features': [
                    {'type_': vision.Feature.Type.FACE_DETECTION},
                    {'type_': vision.Feature.Type.OBJECT_LOCALIZATION},
                    {'type_': vision.Feature.Type.LABEL_DETECTION},
                    {'type_': vision.Feature.Type.SAFE_SEARCH_DETECTION},
                    {'type_': vision.Feature.Type.TEXT_DETECTION}
                ],
            })
            
            # Extract faces
            faces = []
            for face in response.face_annotations:
                faces.append({
                    'detection_confidence': face.detection_confidence,
                    'joy_likelihood': str(face.joy_likelihood),
                    'sorrow_likelihood': str(face.sorrow_likelihood),
                    'anger_likelihood': str(face.anger_likelihood),
                    'surprise_likelihood': str(face.surprise_likelihood),
                    'bounding_poly': self._convert_bounding_poly(face.bounding_poly)
                })
            
            # Extract objects with bounding boxes
            objects = []
            for obj in response.localized_object_annotations:
                objects.append({
                    'name': obj.name,
                    'score': obj.score,
                    'bounding_poly': self._convert_bounding_poly(obj.bounding_poly)
                })
            
            # Extract labels
            labels = []
            for label in response.label_annotations:
                labels.append({
                    'description': label.description,
                    'score': label.score
                })
            
            # Safe search
            safe_search = {
                'adult': str(response.safe_search_annotation.adult),
                'violence': str(response.safe_search_annotation.violence),
                'racy': str(response.safe_search_annotation.racy)
            }
            
            # Classify crimes
            analysis_result = self._classify_crimes(objects, labels, safe_search, faces)
            
            return {
                'category': analysis_result['category'],
                'confidence_score': analysis_result['confidence'],
                'detected_objects': objects,
                'labels': labels,
                'faces': faces,
                'safe_search': safe_search,
                'bounding_boxes': self._extract_all_bounding_boxes(objects, faces),
                'method': 'google_cloud_vision',
                'metadata': {
                    'object_count': len(objects),
                    'face_count': len(faces),
                    'label_count': len(labels),
                    'analysis_timestamp': datetime.utcnow().isoformat()
                }
            }
            
        except ImportError:
            logger.warning("Google Cloud Vision library not installed")
            return None
        except Exception as e:
            logger.error(f"Google Cloud Vision error: {str(e)}", exc_info=True)
            return None
    
    def _analyze_with_gemini(self, image_data: bytes) -> Optional[Dict]:
        """Analyze image using Google Gemini API"""
        if not self.gemini_api_key:
            return None
        
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.gemini_api_key)
            
            # Use Gemini 1.5 Pro Vision model
            try:
                model = genai.GenerativeModel('gemini-1.5-pro')
            except:
                model = genai.GenerativeModel('gemini-pro-vision')
            
            prompt = """Analyze this image for illegal activities. Detect and classify:
1. Weapons (guns, knives, explosives)
2. Drugs (cannabis, cocaine, pills, paraphernalia)
3. Human faces (count and describe)
4. Illegal or suspicious scenes

Provide a detailed analysis with category classification."""
            
            # Prepare image
            img = Image.open(io.BytesIO(image_data))
            
            # Generate content
            response = model.generate_content([prompt, img])
            
            # Parse response
            result_text = response.text if hasattr(response, 'text') else str(response)
            
            # Extract information from response
            category = 'normal'
            confidence = 0.5
            
            result_lower = result_text.lower()
            if any(keyword in result_lower for keyword in self.weapon_keywords):
                category = 'weapons'
                confidence = 0.8
            elif any(keyword in result_lower for keyword in self.drug_keywords):
                category = 'drugs'
                confidence = 0.8
            
            return {
                'category': category,
                'confidence_score': confidence,
                'detected_objects': [],
                'method': 'gemini',
                'raw_response': result_text
            }
            
        except ImportError:
            logger.warning("Gemini library not installed")
            return None
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}", exc_info=True)
            return None
    
    def _classify_crimes(self, objects: List[Dict], labels: List[Dict], 
                         safe_search: Dict, faces: List[Dict]) -> Dict:
        """Classify detected content into crime categories"""
        category = 'normal'
        confidence = 0.0
        
        # Combine all detection text
        all_text = []
        for obj in objects:
            all_text.append(obj.get('name', '').lower())
        for label in labels:
            all_text.append(label.get('description', '').lower())
        
        combined_text = ' '.join(all_text)
        
        # Check for weapons
        weapon_matches = sum(1 for keyword in self.weapon_keywords if keyword in combined_text)
        if weapon_matches > 0:
            category = 'weapons'
            confidence = min(0.5 + (weapon_matches * 0.1), 0.95)
        
        # Check for drugs
        drug_matches = sum(1 for keyword in self.drug_keywords if keyword in combined_text)
        if drug_matches > 0:
            if category == 'normal' or drug_matches > weapon_matches:
                category = 'drugs'
                confidence = min(0.5 + (drug_matches * 0.1), 0.95)
        
        # Check safe search for violence/adult content
        if safe_search:
            violence = safe_search.get('violence', 'UNKNOWN')
            if violence in ['LIKELY', 'VERY_LIKELY']:
                if category == 'normal':
                    category = 'weapons'
                    confidence = 0.7
        
        # Face detection adds context
        if len(faces) > 0 and category != 'normal':
            confidence = min(confidence + 0.1, 0.95)
        
        # If no crime detected but suspicious elements exist
        if category == 'normal' and (len(objects) > 10 or len(faces) > 5):
            confidence = 0.3
        
        return {'category': category, 'confidence': confidence}
    
    def _extract_bounding_poly(self, poly: Dict) -> Optional[Dict]:
        """Extract bounding polygon from API response"""
        if 'vertices' not in poly:
            return None
        
        vertices = poly['vertices']
        if not vertices:
            return None
        
        x_coords = [v.get('x', 0) for v in vertices]
        y_coords = [v.get('y', 0) for v in vertices]
        
        return {
            'x_min': min(x_coords),
            'y_min': min(y_coords),
            'x_max': max(x_coords),
            'y_max': max(y_coords),
            'vertices': vertices
        }
    
    def _convert_bounding_poly(self, poly) -> Optional[Dict]:
        """Convert Google Cloud Vision bounding poly to dict"""
        if not poly or not poly.vertices:
            return None
        
        x_coords = [v.x for v in poly.vertices]
        y_coords = [v.y for v in poly.vertices]
        
        return {
            'x_min': min(x_coords),
            'y_min': min(y_coords),
            'x_max': max(x_coords),
            'y_max': max(y_coords),
            'vertices': [{'x': v.x, 'y': v.y} for v in poly.vertices]
        }
    
    def _extract_all_bounding_boxes(self, objects: List[Dict], faces: List[Dict]) -> List[Dict]:
        """Extract all bounding boxes from objects and faces"""
        boxes = []
        
        for obj in objects:
            if 'bounding_poly' in obj and obj['bounding_poly']:
                boxes.append({
                    'type': 'object',
                    'name': obj.get('name', ''),
                    'box': obj['bounding_poly']
                })
        
        for i, face in enumerate(faces):
            if 'bounding_poly' in face and face['bounding_poly']:
                boxes.append({
                    'type': 'face',
                    'name': f'Face {i+1}',
                    'box': face['bounding_poly']
                })
        
        return boxes
    
    def analyze_image(self, image_url: str) -> Dict:
        """
        Analyze image for illegal content with comprehensive detection
        
        Args:
            image_url: URL of the image to analyze
            
        Returns:
            Dictionary with analysis results including bounding boxes
        """
        logger.info(f"Analyzing image: {image_url}")
        
        # Download image
        image_data = self._download_image(image_url)
        if not image_data:
            return {
                'category': 'normal',
                'confidence_score': 0.0,
                'error': 'Failed to download image',
                'detected_objects': [],
                'faces': [],
                'bounding_boxes': []
            }
        
        # Try different APIs in order of preference
        result = None
        
        # Try Google Vision REST API first
        if self.google_api_key:
            result = self._analyze_with_google_vision_api(image_data)
            if result:
                logger.info(f"Analysis completed using Google Vision API: {result['category']}")
        
        # Try Google Cloud Vision client
        if not result and self.google_credentials:
            result = self._analyze_with_google_cloud_vision(image_data)
            if result:
                logger.info(f"Analysis completed using Google Cloud Vision: {result['category']}")
        
        # Try Gemini as fallback
        if not result and self.use_gemini:
            result = self._analyze_with_gemini(image_data)
            if result:
                logger.info(f"Analysis completed using Gemini: {result['category']}")
        
        # Fallback if no API available
        if not result:
            logger.warning("No vision API configured, using fallback")
            return {
                'category': 'normal',
                'confidence_score': 0.3,
                'method': 'fallback',
                'detected_objects': [],
                'faces': [],
                'bounding_boxes': [],
                'note': 'Configure GOOGLE_VISION_API_KEY or GOOGLE_APPLICATION_CREDENTIALS for full analysis'
            }
        
        return result
    
    def extract_video_frames(self, video_url: str, frame_interval: int = 5) -> List[bytes]:
        """
        Extract frames from video for analysis
        
        Args:
            video_url: URL of the video
            frame_interval: Extract every Nth second
            
        Returns:
            List of frame image data (bytes)
        """
        try:
            import cv2
            import numpy as np
            
            # Download video
            response = requests.get(video_url, timeout=30, stream=True)
            if response.status_code != 200:
                logger.error(f"Failed to download video: HTTP {response.status_code}")
                return []
            
            # Save video temporarily
            import tempfile
            temp_dir = tempfile.gettempdir()
            video_path = os.path.join(temp_dir, f"video_{datetime.now().timestamp()}.mp4")
            with open(video_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Extract frames
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_skip = int(fps * frame_interval)
            
            frames = []
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_count % frame_skip == 0:
                    # Convert frame to bytes
                    _, buffer = cv2.imencode('.jpg', frame)
                    frames.append(buffer.tobytes())
                
                frame_count += 1
            
            cap.release()
            os.remove(video_path)
            
            logger.info(f"Extracted {len(frames)} frames from video")
            return frames
            
        except ImportError:
            logger.error("OpenCV not installed. Install with: pip install opencv-python")
            return []
        except Exception as e:
            logger.error(f"Error extracting video frames: {str(e)}", exc_info=True)
            return []
    
    def analyze_video(self, video_url: str, frame_interval: int = 5) -> Dict:
        """
        Analyze video frames for illegal content
        
        Args:
            video_url: URL of the video to analyze
            frame_interval: Analyze every Nth second
            
        Returns:
            Dictionary with analysis results including timestamps
        """
        logger.info(f"Analyzing video: {video_url}")
        
        # Extract frames
        frames = self.extract_video_frames(video_url, frame_interval)
        if not frames:
            return {
                'category': 'normal',
                'confidence_score': 0.0,
                'error': 'Failed to extract video frames',
                'frame_analyses': []
            }
        
        # Analyze each frame
        frame_analyses = []
        detected_crimes = {'weapons': 0, 'drugs': 0, 'fraud': 0, 'normal': 0}
        max_confidence = 0.0
        overall_category = 'normal'
        
        for i, frame_data in enumerate(frames):
            timestamp = i * frame_interval
            
            # Analyze frame using image analysis
            # Convert frame bytes to base64 for API
            base64_frame = self._image_to_base64(frame_data)
            
            # Use the same analysis methods
            result = None
            if self.google_api_key:
                result = self._analyze_with_google_vision_api(frame_data)
            elif self.google_credentials:
                result = self._analyze_with_google_cloud_vision(frame_data)
            
            if result:
                frame_analyses.append({
                    'timestamp': timestamp,
                    'category': result['category'],
                    'confidence_score': result['confidence_score'],
                    'detected_objects': result.get('detected_objects', []),
                    'faces': result.get('faces', []),
                    'bounding_boxes': result.get('bounding_boxes', [])
                })
                
                detected_crimes[result['category']] += 1
                if result['confidence_score'] > max_confidence:
                    max_confidence = result['confidence_score']
                    overall_category = result['category']
        
        # Determine overall category
        if detected_crimes['weapons'] > detected_crimes['drugs']:
            overall_category = 'weapons'
        elif detected_crimes['drugs'] > 0:
            overall_category = 'drugs'
        
        return {
            'category': overall_category,
            'confidence_score': max_confidence,
            'total_frames_analyzed': len(frame_analyses),
            'frame_analyses': frame_analyses,
            'crime_summary': detected_crimes,
            'method': 'video_frame_analysis'
        }

# Global instance
vision_analyzer = VisionAnalyzer()
