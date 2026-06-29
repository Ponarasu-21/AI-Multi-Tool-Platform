import streamlit as st
import re
from pypdf import PdfReader
from database import log_activity

# Job profiles taxonomy
JOB_PROFILES = {
    "Software Engineer": {
        "core_skills": ["python", "java", "javascript", "c++", "data structures", "algorithms", "git", "sql", "linux"],
        "description": "Develops, tests, and maintains software applications."
    },
    "Data Scientist / ML Engineer": {
        "core_skills": ["python", "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "sql", "r", "statistics"],
        "description": "Builds statistical models, performs predictive analytics, and trains neural networks."
    },
    "Web Developer (Full Stack)": {
        "core_skills": ["html", "css", "javascript", "react", "node.js", "express", "mongodb", "postgresql", "typescript", "git", "api"],
        "description": "Creates responsive web frontends and builds scalable API backends."
    },
    "DevOps / Cloud Engineer": {
        "core_skills": ["docker", "kubernetes", "aws", "git", "ci/cd", "linux", "jenkins", "terraform", "ansible", "azure", "bash"],
        "description": "Manages infrastructure automation, container orchestrations, and deployment pipelines."
    },
    "Product Manager": {
        "core_skills": ["product roadmap", "agile", "scrum", "user research", "jira", "analytics", "market research", "leadership", "communication"],
        "description": "Defines product features, manages release cycles, and aligns engineering with business goals."
    }
}

# General Skill categories for parsing
SKILLS_TAXONOMY = {
    "Programming Languages": ["python", "java", "javascript", "typescript", "c++", "c#", "ruby", "go", "rust", "php", "r", "swift", "kotlin", "sql", "html", "css"],
    "Frameworks & Libraries": ["react", "angular", "vue", "django", "flask", "fastapi", "spring boot", "express", "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy", "bootstrap", "tailwind", "jquery"],
    "Tools & Platforms": ["git", "github", "docker", "kubernetes", "aws", "gcp", "azure", "jenkins", "linux", "jira", "mysql", "postgresql", "mongodb", "redis", "sqlite", "terraform", "ansible"],
    "Methodologies & Soft Skills": ["agile", "scrum", "project management", "product roadmap", "machine learning", "deep learning", "nlp", "computer vision", "analytics", "leadership", "communication", "problem solving", "collaboration"]
}

def extract_text_from_pdf(uploaded_file) -> str:
    """Extracts text content from a PDF file using pypdf."""
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def parse_resume(text: str) -> dict:
    """Scans resume text to extract skills, links, contact info, and structural sections."""
    text_lower = text.lower()
    
    # 1. Extract Skills
    found_skills = {}
    for category, skills in SKILLS_TAXONOMY.items():
        found_skills[category] = []
        for skill in skills:
            # Match skill with word boundaries to avoid false substring positives (e.g. "go" in "good")
            pattern = rf"\b{re.escape(skill)}\b"
            if re.search(pattern, text_lower):
                found_skills[category].append(skill.title())
                
    # 2. Check for Contact Info
    has_email = bool(re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text_lower))
    has_phone = bool(re.search(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b|\b\+?\d{1,4}[-.\s]?\d{1,10}\b", text_lower))
    has_linkedin = "linkedin.com" in text_lower
    has_github = "github.com" in text_lower
    
    # 3. Check for structural sections
    sections = {
        "Experience / History": ["experience", "employment", "work history", "history", "professional experience"],
        "Education": ["education", "academic", "university", "college", "degree"],
        "Projects": ["projects", "personal projects", "portfolio"],
        "Skills Summary": ["skills", "technical skills", "skills summary", "expertise"]
    }
    found_sections = []
    for section_name, keywords in sections.items():
        if any(keyword in text_lower for keyword in keywords):
            found_sections.append(section_name)
            
    # 4. Word count
    word_count = len(text_lower.split())
    
    return {
        "skills": found_skills,
        "has_email": has_email,
        "has_phone": has_phone,
        "has_linkedin": has_linkedin,
        "has_github": has_github,
        "sections": found_sections,
        "word_count": word_count
    }

def calculate_ats_score(parsed_data: dict, target_profile: str) -> tuple[int, dict]:
    """Calculates an ATS score out of 100 based on core metrics."""
    score_breakdown = {}
    total_score = 0
    
    # Flat list of all found skills (lowercased)
    all_found_skills = []
    for category, skills in parsed_data["skills"].items():
        all_found_skills.extend([s.lower() for s in skills])
        
    # 1. Skill Match (Weight: 40 points)
    target_skills = JOB_PROFILES[target_profile]["core_skills"]
    matching_skills = [s for s in target_skills if s in all_found_skills]
    missing_skills = [s for s in target_skills if s not in all_found_skills]
    
    skill_match_ratio = len(matching_skills) / len(target_skills) if target_skills else 0
    skill_score = int(skill_match_ratio * 40)
    total_score += skill_score
    score_breakdown["skills"] = {"score": skill_score, "max": 40, "matched": matching_skills, "missing": missing_skills}
    
    # 2. Structural Integrity (Weight: 30 points)
    # Check sections (Experience, Education, Projects, Skills) - 7.5 points each
    num_sections = len(parsed_data["sections"])
    section_score = int((num_sections / 4) * 30)
    total_score += section_score
    score_breakdown["structure"] = {"score": section_score, "max": 30, "found": parsed_data["sections"]}
    
    # 3. Contact Information (Weight: 20 points)
    # Email (6), Phone (6), LinkedIn (4), GitHub (4)
    contact_score = 0
    contact_found = []
    if parsed_data["has_email"]:
        contact_score += 6
        contact_found.append("Email")
    if parsed_data["has_phone"]:
        contact_score += 6
        contact_found.append("Phone Number")
    if parsed_data["has_linkedin"]:
        contact_score += 4
        contact_found.append("LinkedIn Profile")
    if parsed_data["has_github"]:
        contact_score += 4
        contact_found.append("GitHub Link")
    total_score += contact_score
    score_breakdown["contact"] = {"score": contact_score, "max": 20, "found": contact_found}
    
    # 4. Word Count & Layout Length (Weight: 10 points)
    # Ideal range: 400 - 1000 words
    wc = parsed_data["word_count"]
    if 400 <= wc <= 1000:
        layout_score = 10
    elif 250 <= wc < 400 or 1000 < wc <= 1500:
        layout_score = 7
    else:
        layout_score = 4
    total_score += layout_score
    score_breakdown["layout"] = {"score": layout_score, "max": 10, "word_count": wc}
    
    return total_score, score_breakdown

def run_resume_module(username: str):
    """Renders the Resume Analyzer UI."""
    st.markdown("<h2 class='gradient-subheader'>📄 AI Resume Analyzer (ATS)</h2>", unsafe_allow_html=True)
    st.write("Scan your resume against industry-standard ATS metrics and find skill gaps.")
    
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    
    # Inputs
    target_profile = st.selectbox("Select Target Job Profile:", list(JOB_PROFILES.keys()))
    st.info(f"💡 **Role Focus**: {JOB_PROFILES[target_profile]['description']}")
    
    uploaded_file = st.file_uploader("Upload your resume (PDF format):", type=["pdf"])
    
    if uploaded_file is not None:
        with st.spinner("Extracting text and scanning keywords..."):
            # 1. Parse Text
            try:
                resume_text = extract_text_from_pdf(uploaded_file)
                parsed_data = parse_resume(resume_text)
                
                # Log activity
                log_activity(username, "Resume", "scan_resume", f"Target: {target_profile}, Chars: {len(resume_text)}")
                
                # 2. Calculate score
                ats_score, breakdown = calculate_ats_score(parsed_data, target_profile)
                
                # Display Score Layout
                st.markdown("---")
                st.markdown("### 🏆 Overall ATS Match Score")
                
                # Custom color coding for score
                if ats_score >= 80:
                    score_color = "#34d399" # green
                    verdict = "Excellent Match! Your resume is highly optimized for this role."
                elif ats_score >= 60:
                    score_color = "#fbbf24" # yellow
                    verdict = "Good start, but there are key skill gaps and layout elements to address."
                else:
                    score_color = "#f87171" # red
                    verdict = "Needs Significant Improvement. Your resume lacks crucial contact or skill keywords."
                    
                st.markdown(
                    f"<div style='display:flex; align-items:center;'>"
                    f"<div style='font-size:4rem; font-weight:800; color:{score_color}; margin-right:20px;'>{ats_score}%</div>"
                    f"<div><b>Verdict:</b> {verdict}</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
                
                # Score Breakdown grid
                st.write("")
                st.markdown("#### 📊 Score Breakdown")
                cols = st.columns(4)
                
                with cols[0]:
                    st.metric("Skill Match", f"{breakdown['skills']['score']}/{breakdown['skills']['max']}")
                with cols[1]:
                    st.metric("Structure", f"{breakdown['structure']['score']}/{breakdown['structure']['max']}")
                with cols[2]:
                    st.metric("Contact Info", f"{breakdown['contact']['score']}/{breakdown['contact']['max']}")
                with cols[3]:
                    st.metric("Layout & Length", f"{breakdown['layout']['score']}/{breakdown['layout']['max']}")
                    
                # Details columns
                c1, c2 = st.columns(2)
                
                with c1:
                    st.markdown("### 🛠️ Skills Extracted")
                    for category, skills in parsed_data["skills"].items():
                        if skills:
                            st.write(f"**{category}**:")
                            st.write(", ".join(skills))
                        else:
                            st.write(f"**{category}**: _None identified_")
                            
                    st.markdown("### 🏢 Section Checks")
                    all_sections = ["Experience / History", "Education", "Projects", "Skills Summary"]
                    for sec in all_sections:
                        found = "✅" if sec in breakdown["structure"]["found"] else "❌"
                        st.write(f"{found} {sec}")
                        
                with c2:
                    st.markdown("### 🎯 Role Alignment Feedback")
                    
                    matched = breakdown["skills"]["matched"]
                    missing = breakdown["skills"]["missing"]
                    
                    if matched:
                        st.success(f"**Matching core skills found ({len(matched)}):**\n" + ", ".join([m.upper() for m in matched]))
                    if missing:
                        st.error(f"**Missing core skills ({len(missing)}):**\n" + ", ".join([m.upper() for m in missing]))
                        
                    st.markdown("### 🚀 Improvement Recommendations")
                    suggestions = []
                    
                    # Contact suggestion
                    missing_contacts = [c for c in ["Email", "Phone Number", "LinkedIn Profile", "GitHub Link"] if c not in breakdown["contact"]["found"]]
                    if missing_contacts:
                        suggestions.append(f"• **Add missing contact info**: Include your {', '.join(missing_contacts)}.")
                        
                    # Structure suggestions
                    missing_sections = [s for s in ["Experience / History", "Education", "Projects", "Skills Summary"] if s not in breakdown["structure"]["found"]]
                    if missing_sections:
                        suggestions.append(f"• **Incorporate missing sections**: Create explicit headings for {', '.join(missing_sections)}.")
                        
                    # Word count suggestions
                    wc = breakdown["layout"]["word_count"]
                    if wc < 400:
                        suggestions.append(f"• **Elaborate details**: Your resume is very short ({wc} words). Expand on project descriptions and work achievements.")
                    elif wc > 1000:
                        suggestions.append(f"• **Condense content**: Your resume is quite wordy ({wc} words). Try to limit the document to 1-2 pages of concise bullets.")
                        
                    # Skill suggestions
                    if missing:
                        suggestions.append(f"• **Insert keywords**: Naturally work the missing skills ({', '.join(missing[:4])}) into your bullet points.")
                        
                    # Default suggestion
                    suggestions.append("• **Use action verbs**: Begin bullet points with action words like *Optimized*, *Architected*, *Spearheaded*, or *Standardized*.")
                    
                    for sug in suggestions:
                        st.write(sug)
                        
            except Exception as e:
                st.error(f"Failed to scan PDF: {e}. Ensure the PDF is not encrypted or corrupted.")
                
    st.markdown("</div>", unsafe_allow_html=True)
