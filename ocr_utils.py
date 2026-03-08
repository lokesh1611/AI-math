import cv2
import numpy as np
import easyocr
from PIL import Image
import re

class OCRProcessor:
    def __init__(self):
        self.reader = easyocr.Reader(['en'])
    
    def preprocess_image(self, image):
        """Preprocess image for better OCR accuracy"""
        # Convert to numpy array if PIL Image
        if isinstance(image, Image.Image):
            image = np.array(image)
        
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)
        
        # Denoise
        denoised = cv2.medianBlur(thresh, 3)
        
        # Resize if too small
        height, width = denoised.shape
        if width < 500:
            scale = 500 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            denoised = cv2.resize(denoised, (new_width, new_height))
        
        return denoised
    
    def extract_text(self, image):
        """Extract text from image using EasyOCR"""
        try:
            # Preprocess image
            processed = self.preprocess_image(image)
            
            # Perform OCR
            results = self.reader.readtext(processed)
            
            # Extract and combine text
            text = ' '.join([result[1] for result in results])
            
            # Clean up common OCR errors
            text = self.clean_ocr_text(text)
            
            return text.strip()
        except Exception as e:
            return f"OCR Error: {str(e)}"
    
    def clean_ocr_text(self, text):
        """Clean common OCR errors in mathematical expressions"""
        # Replace common misrecognitions
        replacements = {
            '€': 'x',
            '¢': 'c',
            '£': 'L',
            '§': 's',
            '0': '0',  # Keep as is, but might be 'O'
            'O': '0' if text.find('O') > -1 else 'O',
            'l': '1' if text.find('l') > -1 else 'l',
            'I': '1' if text.find('I') > -1 else 'I',
            '\\': '',
            '"': '',
            "'": ''
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Remove extra spaces
        text = ' '.join(text.split())
        
        return text
    
    def extract_equation(self, text):
        """Extract equation from text"""
        # Look for equation patterns
        patterns = [
            r'([xXyYa-zA-Z0-9\+\-\*\/\^\(\)\=\s]+)',  # Basic equation
            r'([0-9]+[xX]?\s*[\+\-\=]\s*[0-9]+[xX]?)',  # Linear equations
            r'([xX]\^2\s*[\+\-\=]\s*[0-9]+)',  # Quadratic
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return text