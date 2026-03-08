import sympy as sp
from sympy.parsing.latex import parse_latex
import re

class EquationSolver:
    def __init__(self):
        self.x = sp.symbols('x')
    
    def parse_equation(self, equation_str):
        """Parse equation string to sympy expression"""
        try:
            # Clean equation string
            equation_str = equation_str.replace(' ', '')
            
            # Handle equals sign
            if '=' in equation_str:
                left, right = equation_str.split('=')
                expr = sp.sympify(f"{left} - ({right})")
            else:
                expr = sp.sympify(equation_str)
            
            return expr
        except:
            # Try latex parsing if sympify fails
            try:
                expr = parse_latex(equation_str)
                return expr
            except:
                return None
    
    def solve_linear(self, equation):
        """Solve linear equation"""
        try:
            # Convert to expression
            expr = self.parse_equation(equation)
            if expr is None:
                return None, "Could not parse equation"
            
            # Solve
            solution = sp.solve(expr, self.x)
            
            if not solution:
                return None, "No solution found"
            
            return solution, None
        except Exception as e:
            return None, str(e)
    
    def solve_quadratic(self, equation):
        """Solve quadratic equation"""
        try:
            expr = self.parse_equation(equation)
            if expr is None:
                return None, "Could not parse equation"
            
            # Get polynomial form
            poly = sp.poly(expr, self.x)
            
            # Check if quadratic
            if poly.degree() != 2:
                return None, "Not a quadratic equation"
            
            # Solve
            solutions = sp.solve(expr, self.x)
            
            return solutions, None
        except Exception as e:
            return None, str(e)
    
    def generate_steps(self, equation):
        """Generate step-by-step solution"""
        steps = []
        
        try:
            expr = self.parse_equation(equation)
            if expr is None:
                return ["Could not parse equation"]
            
            # Step 1: Original equation
            steps.append(f"**Step 1:** Original equation: ${equation}$")
            
            # Step 2: Simplify if possible
            simplified = sp.simplify(expr)
            if simplified != expr:
                steps.append(f"**Step 2:** Simplify: ${sp.latex(simplified)} = 0$")
                step_num = 3
            else:
                step_num = 2
            
            # Step 3: Identify equation type
            poly = sp.poly(expr, self.x)
            degree = poly.degree()
            
            if degree == 1:
                steps.append(f"**Step {step_num}:** This is a linear equation.")
                step_num += 1
                
                # Solve linear
                solution = sp.solve(expr, self.x)
                if solution:
                    steps.append(f"**Step {step_num}:** Isolate x: $x = {sp.latex(solution[0])}$")
            
            elif degree == 2:
                steps.append(f"**Step {step_num}:** This is a quadratic equation.")
                step_num += 1
                
                # Get coefficients
                coeffs = poly.all_coeffs()
                a, b, c = coeffs[0], coeffs[1] if len(coeffs) > 1 else 0, coeffs[2] if len(coeffs) > 2 else 0
                
                steps.append(f"**Step {step_num}:** Identify coefficients: a = {a}, b = {b}, c = {c}")
                step_num += 1
                
                # Discriminant
                discriminant = b**2 - 4*a*c
                steps.append(f"**Step {step_num}:** Calculate discriminant: Δ = b² - 4ac = {discriminant}")
                step_num += 1
                
                if discriminant > 0:
                    steps.append(f"**Step {step_num}:** Δ > 0, so two real solutions exist.")
                elif discriminant == 0:
                    steps.append(f"**Step {step_num}:** Δ = 0, so one real solution exists.")
                else:
                    steps.append(f"**Step {step_num}:** Δ < 0, so two complex solutions exist.")
                
                step_num += 1
                
                # Apply quadratic formula
                steps.append(f"**Step {step_num}:** Apply quadratic formula: $x = \\frac{{-b \\pm \\sqrt{{Δ}}}}{{2a}}$")
                
                # Calculate solutions
                solutions = sp.solve(expr, self.x)
                if solutions:
                    step_num += 1
                    if len(solutions) == 1:
                        steps.append(f"**Step {step_num}:** Solution: $x = {sp.latex(solutions[0])}$")
                    else:
                        steps.append(f"**Step {step_num}:** Solutions: $x = {sp.latex(solutions[0])}$ or $x = {sp.latex(solutions[1])}$")
            
            else:
                steps.append(f"**Step {step_num}:** This is a degree {degree} equation.")
            
            # Final answer
            solutions = sp.solve(expr, self.x)
            if solutions:
                steps.append(f"\n**Final Answer:** ${sp.latex(solutions)}$")
            
        except Exception as e:
            steps.append(f"Error generating steps: {str(e)}")
        
        return steps
    
    def solve(self, equation):
        """Main solving function"""
        try:
            expr = self.parse_equation(equation)
            if expr is None:
                return None, "Could not parse equation"
            
            solutions = sp.solve(expr, self.x)
            return solutions, None
        except Exception as e:
            return None, str(e)