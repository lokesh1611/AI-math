import streamlit as st
import google.generativeai as genai
from PIL import Image
import os
from dotenv import load_dotenv
import time
import tempfile

# Import utility modules
from utils.ocr_utils import OCRProcessor
from utils.solver import EquationSolver
from utils.mistake_check import MistakeDetector
from utils.export_utils import ExportUtils
from utils.response_utils import ResponseFormatter

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(
    page_title="AI Math Tutor",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #424242;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background-color: #f5f5f5;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .success-text {
        color: #4CAF50;
        font-weight: bold;
    }
    .error-text {
        color: #f44336;
        font-weight: bold;
    }
    .step-container {
        background-color: #ffffff;
        padding: 1rem;
        border-left: 4px solid #1E88E5;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .mistake-alert {
        background-color: #ffebee;
        padding: 1rem;
        border-left: 4px solid #f44336;
        margin: 1rem 0;
    }
    .hint-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-left: 4px solid #2196F3;
        margin: 1rem 0;
    }
    .equation-display {
        font-size: 1.5rem;
        background-color: #fafafa;
        padding: 1rem;
        border-radius: 5px;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed' not in st.session_state:
    st.session_state.processed = False
if 'equation' not in st.session_state:
    st.session_state.equation = ""
if 'steps' not in st.session_state:
    st.session_state.steps = []
if 'mistakes' not in st.session_state:
    st.session_state.mistakes = []
if 'hints' not in st.session_state:
    st.session_state.hints = []
if 'solution' not in st.session_state:
    st.session_state.solution = None
if 'ocr_text' not in st.session_state:  # ADDED: missing session state
    st.session_state.ocr_text = ""

# Initialize components
@st.cache_resource
def init_components():
    """Initialize all components"""
    # Configure Gemini
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
    
    return {
        'ocr': OCRProcessor(),
        'solver': EquationSolver(),
        'detector': MistakeDetector(),
        'exporter': ExportUtils(),
        'formatter': ResponseFormatter()
    }

components = init_components()

def process_with_gemini(image, ocr_text):
    """Use Gemini to enhance equation extraction"""
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')  # FIXED: Changed model name
        
        prompt = f"""
        You are a math expert. I have an image of an algebra problem.
        
        OCR extracted this text: "{ocr_text}"
        
        Please:
        1. Correct any OCR errors in the mathematical expression
        2. Convert it to proper LaTeX format
        3. Identify the type of equation (linear, quadratic, etc.)
        
        Return ONLY the corrected equation in LaTeX format, nothing else.
        """
        
        response = model.generate_content([prompt, image])
        return response.text.strip()
    except Exception as e:
        return ocr_text

def solve_equation(equation):
    """Main solving pipeline"""
    with st.spinner('🧮 Solving equation...'):
        # Solve equation
        solutions, error = components['solver'].solve(equation)
        
        if error:
            st.error(f"Error solving equation: {error}")
            return None, [], [], []
        
        # Generate steps
        steps = components['solver'].generate_steps(equation)
        
        # Detect mistakes
        mistakes = components['detector'].detect_all_mistakes(equation, steps)
        
        # Get hints
        hints = components['detector'].get_hints(equation)
        
        return solutions, steps, mistakes, hints

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/artificial-intelligence.png", width=100)
    st.title("AI Math Tutor")
    st.markdown("---")
    
    st.markdown("### 📋 How to Use")
    st.markdown("""
    1. Upload an image of your algebra problem
    2. Wait for OCR processing
    3. Review the extracted equation
    4. Click 'Solve' for step-by-step solution
    5. Export results if needed
    """)
    
    st.markdown("---")
    st.markdown("### 📚 Supported Equations")
    st.markdown("""
    - Linear equations (ax + b = c)
    - Quadratic equations (ax² + bx + c = 0)
    - Basic algebraic expressions
    - Simple fractions
    """)
    
    st.markdown("---")
    st.markdown("### 🔑 Features")
    st.markdown("""
    - ✅ OCR Image Recognition
    - ✅ LaTeX Conversion
    - ✅ Step-by-Step Solutions
    - ✅ Mistake Detection
    - ✅ PDF/Word Export
    """)

# Main content
st.markdown('<h1 class="main-header">🧮 AI Math Tutor</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Upload an image of your algebra problem and get step-by-step solutions</p>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3 = st.tabs(["📤 Upload & Solve", "📖 How It Works", "ℹ️ About"])

with tab1:
    # File upload
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose an image of your algebra problem",
            type=['png', 'jpg', 'jpeg', 'gif', 'bmp'],
            help="Upload a clear image of handwritten or printed algebra equation"
        )
    
    with col2:
        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
    
    if uploaded_file:
        # Process image
        image = Image.open(uploaded_file)
        
        # OCR Processing
        with st.expander("🔍 OCR Processing", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🔍 Extract Text with OCR", use_container_width=True):
                    with st.spinner('Extracting text from image...'):
                        ocr_text = components['ocr'].extract_text(image)
                        st.session_state.ocr_text = ocr_text
                        
                        # Try Gemini enhancement
                        if os.getenv("GEMINI_API_KEY"):
                            enhanced = process_with_gemini(image, ocr_text)
                            st.session_state.equation = enhanced
                        else:
                            st.session_state.equation = components['ocr'].extract_equation(ocr_text)
                        
                        st.session_state.processed = True
            
            with col2:
                if st.button("🧮 Use Gemini AI", use_container_width=True):
                    if os.getenv("GEMINI_API_KEY"):
                        with st.spinner('Using AI to process image...'):
                            ocr_text = components['ocr'].extract_text(image)
                            enhanced = process_with_gemini(image, ocr_text)
                            st.session_state.equation = enhanced
                            st.session_state.processed = True
                    else:
                        st.error("Gemini API key not configured. Please add to .env file")
        
        # Display extracted equation
        if st.session_state.processed:
            st.markdown("### 📝 Extracted Equation")
            st.markdown(f'<div class="equation-display">${st.session_state.equation}$</div>', unsafe_allow_html=True)
            
            # Manual editing option
            edit_eq = st.text_input("Edit equation if needed:", value=st.session_state.equation)
            if edit_eq != st.session_state.equation:
                st.session_state.equation = edit_eq
            
            # Solve button
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🚀 Solve Equation", type="primary", use_container_width=True):
                    solutions, steps, mistakes, hints = solve_equation(st.session_state.equation)
                    
                    if solutions is not None:
                        st.session_state.solution = solutions
                        st.session_state.steps = steps
                        st.session_state.mistakes = mistakes
                        st.session_state.hints = hints
                        
                        st.success("✅ Equation solved successfully!")
                    else:
                        st.error("Could not solve the equation. Please check the format.")
            
            with col2:
                if st.session_state.steps:
                    # Export PDF
                    pdf_path = components['exporter'].export_to_pdf(
                        st.session_state.equation,
                        st.session_state.steps,
                        st.session_state.mistakes,
                        st.session_state.hints
                    )
                    if pdf_path:
                        with open(pdf_path, "rb") as f:
                            st.download_button(
                                "📥 Download PDF",
                                f,
                                file_name=os.path.basename(pdf_path),
                                mime="application/pdf",
                                use_container_width=True
                            )
            
            with col3:
                if st.session_state.steps:
                    # Export Word
                    word_path = components['exporter'].export_to_word(
                        st.session_state.equation,
                        st.session_state.steps,
                        st.session_state.mistakes,
                        st.session_state.hints
                    )
                    if word_path:
                        with open(word_path, "rb") as f:
                            st.download_button(
                                "📥 Download Word",
                                f,
                                file_name=os.path.basename(word_path),
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                use_container_width=True
                            )
            
            # Display results
            if st.session_state.steps:
                st.markdown("---")
                st.markdown("### 📊 Solution")
                
                # Solution steps
                st.markdown("#### Step-by-Step Solution")
                for i, step in enumerate(st.session_state.steps):
                    with st.container():
                        st.markdown(f'<div class="step-container">{step}</div>', unsafe_allow_html=True)
                
                # Mistakes detected
                if st.session_state.mistakes:
                    st.markdown("#### ⚠️ Potential Mistakes Detected")
                    for mistake in st.session_state.mistakes:
                        with st.container():
                            st.markdown(f'''
                            <div class="mistake-alert">
                                <strong>{mistake["type"]}:</strong> {mistake["description"]}<br>
                                <small>Location: {mistake["location"]}</small>
                            </div>
                            ''', unsafe_allow_html=True)
                
                # Hints
                if st.session_state.hints:
                    st.markdown("#### 💡 Helpful Hints")
                    for hint in st.session_state.hints:
                        with st.container():
                            st.markdown(f'<div class="hint-box">{hint}</div>', unsafe_allow_html=True)
                
                # Final answer
                if st.session_state.solution:
                    st.markdown("#### ✅ Final Answer")
                    # FIXED: Convert solution to string properly
                    solution_str = str(st.session_state.solution)
                    st.markdown(f'<div class="equation-display">${solution_str}$</div>', unsafe_allow_html=True)

with tab2:
    st.markdown("### 📖 How AI Math Tutor Works")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 1. Image Upload
        - Upload handwritten or printed algebra problems
        - Supports PNG, JPG, JPEG formats
        - Automatic image preprocessing
        
        #### 2. OCR Processing
        - Extracts text and symbols from image
        - Handles handwritten and printed text
        - Converts to machine-readable format
        
        #### 3. AI Enhancement
        - Gemini AI corrects OCR errors
        - Converts to proper LaTeX format
        - Identifies equation type
        """)
    
    with col2:
        st.markdown("""
        #### 4. Symbolic Solving
        - SymPy engine solves equations
        - Handles linear and quadratic equations
        - Generates exact solutions
        
        #### 5. Step Generation
        - Breaks down solution into steps
        - Explains each mathematical operation
        - Shows intermediate results
        
        #### 6. Mistake Detection
        - Identifies common algebra errors
        - Provides corrective feedback
        - Offers learning hints
        """)
    
    # Example - FIXED: Removed the extra quote
    st.markdown("### 🎯 Example")
    st.markdown("""
    **Input Equation:** $2x + 5 = 13$
    
    **Generated Steps:**
    1. Original equation: $2x + 5 = 13$
    2. Subtract 5 from both sides: $2x = 8$
    3. Divide both sides by 2: $x = 4$
    
    **Final Answer:** $x = 4$
    """)

with tab3:
    st.markdown("### ℹ️ About AI Math Tutor")
    
    st.markdown("""
    AI Math Tutor is an intelligent educational platform that helps students solve algebra problems 
    by simply taking a photo of their equation.
    
    #### 🎯 Key Features
    - **Image Recognition**: Converts handwritten/printed equations to digital format
    - **Step-by-Step Solutions**: Shows complete problem-solving process
    - **Mistake Detection**: Identifies common algebra errors
    - **Export Options**: Save solutions as PDF or Word documents
    
    #### 🛠️ Technology Stack
    - **Frontend**: Streamlit
    - **OCR**: EasyOCR
    - **AI Model**: Google Gemini 1.5 Flash
    - **Math Engine**: SymPy
    - **Export**: FPDF, python-docx
    
    #### 👨‍🏫 For Students
    - Learn at your own pace
    - Understand common mistakes
    - Get instant feedback
    - Practice with real problems
    
    #### 👩‍🏫 For Teachers
    - Generate solution keys
    - Identify common student errors
    - Create practice materials
    - Export formatted solutions
    """)
    
    st.markdown("---")
    st.markdown("### 📞 Contact & Support")
    st.markdown("""
    For issues or feature requests, please contact:
    - Email: support@aimathtutor.com
    - GitHub: github.com/aimathtutor
    - Documentation: docs.aimathtutor.com
    """)

# Footer
st.markdown("---")
st.markdown(
    
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>AI Math Tutor © 2024 | Made with ❤️ for students everywhere</p>
        <p style='font-size: 0.8rem;'>Powered by Google Gemini AI and Streamlit</p>
    </div>
    
    unsafe_allow_html=True
)

# FIXED: Cleanup old export files - removed the dash at the beginning
if 'cleanup_run' not in st.session_state:
    components['exporter'].cleanup_old_files()
    st.session_state.cleanup_run = True