import re
import sympy as sp

class MistakeDetector:
    def __init__(self):
        self.common_mistakes = []
    
    def check_sign_errors(self, equation):
        """Check for common sign errors"""
        errors = []
        
        # Check for double negatives
        if '--' in equation:
            errors.append({
                'type': 'Sign Error',
                'description': 'Double negative detected. Remember: -- becomes +',
                'location': equation
            })
        
        # Check for sign changes when moving terms
        if '=' in equation:
            left, right = equation.split('=')
            # Look for missing sign changes
            if '+ ' + left.strip() in right or '- ' + left.strip() in right:
                errors.append({
                    'type': 'Transposition Error',
                    'description': 'When moving terms across =, remember to change the sign',
                    'location': equation
                })
        
        return errors
    
    def check_distribution(self, equation):
        """Check for distribution errors"""
        errors = []
        
        # Pattern for distribution: a(b + c)
        pattern = r'(\d+)\s*\(\s*([^)]+)\s*\)'
        matches = re.findall(pattern, equation)
        
        for match in matches:
            coefficient = match[0]
            inside = match[1]
            
            # Check if coefficient is distributed properly
            if '+' in inside and coefficient not in inside:
                errors.append({
                    'type': 'Distribution Error',
                    'description': f'Remember to multiply {coefficient} with all terms inside parentheses',
                    'location': f'{coefficient}({inside})'
                })
        
        return errors
    
    def check_arithmetic(self, equation):
        """Check for arithmetic mistakes"""
        errors = []
        
        # Check for common arithmetic patterns
        # Example: x + x = 2x (but sometimes students write x + x = x²)
        if 'x + x' in equation:
            errors.append({
                'type': 'Arithmetic Error',
                'description': 'x + x = 2x (not x²)',
                'location': 'x + x'
            })
        
        # Check for x * x = x² (sometimes written as 2x)
        if 'x * x' in equation or 'x·x' in equation or 'xx' in equation:
            if '2x' in equation:
                errors.append({
                    'type': 'Multiplication Error',
                    'description': 'x · x = x² (not 2x)',
                    'location': 'x * x'
                })
        
        return errors
    
    def check_quadratic_formula(self, equation):
        """Check quadratic formula application"""
        errors = []
        
        # Look for quadratic form: ax² + bx + c = 0
        if 'x^2' in equation or 'x²' in equation:
            if '√' not in equation:  # They might have forgotten square root
                errors.append({
                    'type': 'Quadratic Formula',
                    'description': 'For quadratic equations, remember to use the quadratic formula: x = [-b ± √(b² - 4ac)]/(2a)',
                    'location': equation
                })
        
        return errors
    
    def check_division_by_zero(self, equation):
        """Check for potential division by zero"""
        errors = []
        
        # Look for division patterns
        pattern = r'/(\d+)'
        matches = re.findall(pattern, equation)
        
        for match in matches:
            if match == '0':
                errors.append({
                    'type': 'Division by Zero',
                    'description': 'Cannot divide by zero!',
                    'location': f'/{match}'
                })
        
        return errors
    
    def detect_all_mistakes(self, equation, solution_steps=None):
        """Run all mistake checks"""
        all_errors = []
        
        # Run individual checks
        all_errors.extend(self.check_sign_errors(equation))
        all_errors.extend(self.check_distribution(equation))
        all_errors.extend(self.check_arithmetic(equation))
        all_errors.extend(self.check_quadratic_formula(equation))
        all_errors.extend(self.check_division_by_zero(equation))
        
        # Check solution steps if provided
        if solution_steps:
            for step in solution_steps:
                if 'step' in step.lower():
                    # Check each step for errors
                    if '=' in step and '=' not in equation:
                        step_errors = self.check_sign_errors(step)
                        all_errors.extend(step_errors)
        
        return all_errors
    
    def get_hints(self, equation):
        """Generate helpful hints based on equation type"""
        hints = []
        
        if 'x^2' in equation or 'x²' in equation:
            hints.append("💡 Hint: For quadratic equations, you can factor, complete the square, or use the quadratic formula.")
        
        if '(' in equation and ')' in equation:
            hints.append("💡 Hint: Remember to distribute multiplication across parentheses.")
        
        if '=' in equation:
            hints.append("💡 Hint: Whatever you do to one side of the equation, do to the other.")
        
        if '/' in equation:
            hints.append("💡 Hint: When working with fractions, find a common denominator.")
        
        return hints