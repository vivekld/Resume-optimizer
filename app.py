import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
import docx
import os
from dotenv import load_dotenv
from io import BytesIO

# ---------------------------
# Load API key from .env file
# ---------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ API key not found! Ensure you have a valid .env file with GEMINI_API_KEY.")
    st.stop()

# Configure Gemini API
genai.configure(api_key=api_key)

# ---------------------------
# Functions
# ---------------------------

# Extract text from PDF
def extract_text_from_pdf(pdf_file):
    doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
    text = "\n".join([page.get_text() for page in doc])
    pdf_file.seek(0)  # Reset pointer for reuse
    return text

# Extract text from DOCX
def extract_text_from_docx(docx_file):
    doc = docx.Document(docx_file)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text

# AI Analysis using Gemini
def analyze_resume(resume_text, job_desc_text):
    prompt = f"""
    I have a resume and a job description. Analyze the skill gaps and suggest improvements.

    **Resume:**
    {resume_text}

    **Job Description:**
    {job_desc_text}

    Provide a revised resume optimized for the job in this structured format:

    **[Your Name]**  
    [Your Contact Information]  

    **Summary:**  
    [Brief summary about your skills and experience]  

    **Skills:**  
    - Skill 1  
    - Skill 2  
    - Skill 3  

    **Experience:**  
    **[Job Title]** - [Company Name] (Month/Year - Present)  
    - Key achievement or responsibility  
    - Key achievement or responsibility  

    **Education:**  
    [Degree], [University Name] - [Year]  

    Ensure the resume is well-formatted and professional.
    """
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text if response and hasattr(response, "text") else "Error in AI response."
    except Exception as e:
        return f"Error: {str(e)}"

# ---------------------------
# Streamlit UI
# ---------------------------
st.title("AI Resume Optimizer 🚀")

# File uploaders
resume_file = st.file_uploader("📄 Upload your Resume (PDF or DOCX)", type=["pdf", "docx"])
jd_file = st.file_uploader("📑 Upload Job Description (PDF, DOCX, or TXT)", type=["pdf", "docx", "txt"])

optimized_resume = ""

if st.button("Analyze & Optimize"):
    if resume_file and jd_file:
        # Extract resume text
        if resume_file.type == "application/pdf":
            resume_text = extract_text_from_pdf(resume_file)
        else:
            resume_text = extract_text_from_docx(resume_file)

        # Extract job description text
        if jd_file.type == "application/pdf":
            jd_text = extract_text_from_pdf(jd_file)
        elif jd_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            jd_text = extract_text_from_docx(jd_file)
        else:
            jd_text = jd_file.getvalue().decode("utf-8")

        # Get AI-generated optimized resume
        with st.spinner("🤖 Analyzing your resume..."):
            optimized_resume = analyze_resume(resume_text, jd_text)

        if optimized_resume and "Error" not in optimized_resume:
            st.subheader("✨ Optimized Resume:")
            updated_resume = st.text_area("Edit if needed:", optimized_resume, height=400)

            # Convert to downloadable DOCX
            output_doc = BytesIO()
            doc_out = docx.Document()

            for section in updated_resume.split("\n\n"):
                if section.strip():  # Avoid empty lines
                    if section.strip().startswith("- "):
                        doc_out.add_paragraph(section.strip()[2:], style="List Bullet")
                    else:
                        doc_out.add_paragraph(section.strip())

            doc_out.save(output_doc)
            output_doc.seek(0)

            st.download_button(
                label="⬇️ Download Optimized Resume",
                data=output_doc,
                file_name="optimized_resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        else:
            st.error("⚠️ AI failed to generate an optimized resume. Please try again.")
    else:
        st.warning("⚠️ Please upload both a resume and a job description.")
