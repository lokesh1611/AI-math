import json
import re

class ResponseFormatter:
    @staticmethod
    def clean_json_response(response_text):
        """Clean and parse JSON response from AI"""
        try:
            # Remove markdown code blocks
            response_text = re.sub(r'```json\s*', '', response_text)
            response_text = re.sub(r'```\s*', '', response_text)
            
            # Find JSON object
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                response_text = json_match.group()
            
            # Parse JSON
            return json.loads(response_text)
        except:
            return None
    
    @staticmethod
    def format_solution_response(equation, steps, answer, confidence=0.9):
        """Format solution response for API"""
        return {
            'success': True,
            'equation': equation,
            'steps': steps,
            'answer': answer,
            'confidence': confidence
        }
    
    @staticmethod
    def format_error_response(message, error_type="general"):
        """Format error response"""
        return {
            'success': False,
            'error': message,
            'error_type': error_type
        }
    
    @staticmethod
    def extract_latex(text):
        """Extract LaTeX from text"""
        latex_patterns = [
            r'\$\$(.*?)\$\$',
            r'\$(.*?)\$',
            r'\\\[(.*?)\\\]',
            r'\\\((.*?)\\\)'
        ]
        
        for pattern in latex_patterns:
            matches = re.findall(pattern, text, re.DOTALL)
            if matches:
                return matches[0]
        
        return text