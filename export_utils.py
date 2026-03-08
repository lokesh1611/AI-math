from fpdf import FPDF
from docx import Document
from datetime import datetime
import os

class ExportUtils:
    def __init__(self, export_dir="temp"):
        self.export_dir = export_dir
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
    
    def generate_filename(self, prefix="solution"):
        """Generate unique filename with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{timestamp}"
    
    def export_to_pdf(self, equation, steps, mistakes=None, hints=None):
        """Export solution to PDF"""
        try:
            filename = self.generate_filename("math_solution")
            filepath = os.path.join(self.export_dir, f"{filename}.pdf")
            
            pdf = FPDF()
            pdf.add_page()
            
            # Set font
            pdf.set_font("Arial", "B", 16)
            
            # Title
            pdf.cell(200, 10, "AI Math Tutor - Solution", ln=True, align='C')
            pdf.ln(10)
            
            # Date
            pdf.set_font("Arial", "", 10)
            pdf.cell(200, 10, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
            pdf.ln(10)
            
            # Equation
            pdf.set_font("Arial", "B", 12)
            pdf.cell(200, 10, "Equation:", ln=True)
            pdf.set_font("Arial", "", 12)
            pdf.multi_cell(0, 10, equation)
            pdf.ln(5)
            
            # Steps
            pdf.set_font("Arial", "B", 12)
            pdf.cell(200, 10, "Step-by-Step Solution:", ln=True)
            pdf.set_font("Arial", "", 11)
            
            for i, step in enumerate(steps, 1):
                # Clean step text (remove markdown)
                clean_step = step.replace('**', '').replace('$', '')
                pdf.multi_cell(0, 8, clean_step)
                pdf.ln(2)
            
            # Mistakes (if any)
            if mistakes and len(mistakes) > 0:
                pdf.ln(5)
                pdf.set_font("Arial", "B", 12)
                pdf.set_text_color(255, 0, 0)  # Red
                pdf.cell(200, 10, "Potential Mistakes Detected:", ln=True)
                pdf.set_font("Arial", "", 11)
                pdf.set_text_color(0, 0, 0)  # Black
                
                for mistake in mistakes:
                    pdf.multi_cell(0, 8, f"• {mistake['type']}: {mistake['description']}")
                    pdf.ln(1)
            
            # Hints
            if hints and len(hints) > 0:
                pdf.ln(5)
                pdf.set_font("Arial", "B", 12)
                pdf.set_text_color(0, 0, 255)  # Blue
                pdf.cell(200, 10, "Helpful Hints:", ln=True)
                pdf.set_font("Arial", "", 11)
                pdf.set_text_color(0, 0, 0)  # Black
                
                for hint in hints:
                    pdf.multi_cell(0, 8, f"• {hint}")
                    pdf.ln(1)
            
            pdf.output(filepath)
            return filepath
        except Exception as e:
            return None
    
    def export_to_word(self, equation, steps, mistakes=None, hints=None):
        """Export solution to Word document"""
        try:
            filename = self.generate_filename("math_solution")
            filepath = os.path.join(self.export_dir, f"{filename}.docx")
            
            doc = Document()
            
            # Title
            doc.add_heading('AI Math Tutor - Solution', 0)
            
            # Date
            doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Equation
            doc.add_heading('Equation:', level=1)
            doc.add_paragraph(equation)
            
            # Steps
            doc.add_heading('Step-by-Step Solution:', level=1)
            for step in steps:
                # Clean step text
                clean_step = step.replace('**', '').replace('$', '')
                doc.add_paragraph(clean_step, style='List Number')
            
            # Mistakes
            if mistakes and len(mistakes) > 0:
                doc.add_heading('Potential Mistakes Detected:', level=1)
                for mistake in mistakes:
                    p = doc.add_paragraph()
                    p.add_run(f"{mistake['type']}: ").bold = True
                    p.add_run(mistake['description'])
            
            # Hints
            if hints and len(hints) > 0:
                doc.add_heading('Helpful Hints:', level=1)
                for hint in hints:
                    doc.add_paragraph(hint, style='List Bullet')
            
            doc.save(filepath)
            return filepath
        except Exception as e:
            return None
    
    def cleanup_old_files(self, max_age_hours=24):
        """Clean up old export files"""
        import time
        current_time = time.time()
        
        for filename in os.listdir(self.export_dir):
            filepath = os.path.join(self.export_dir, filename)
            if os.path.isfile(filepath):
                file_age = current_time - os.path.getmtime(filepath)
                if file_age > max_age_hours * 3600:
                    os.remove(filepath)