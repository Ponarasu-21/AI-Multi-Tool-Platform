import streamlit as st
import random
from database import log_activity

# Check deep learning status
try:
    import torch
    from transformers import pipeline
    HAS_DEEP_LEARNING = True
except ImportError:
    HAS_DEEP_LEARNING = False

@st.cache_resource
def load_generator_pipeline():
    """Loads a lightweight HF generator if deep learning is enabled."""
    if not HAS_DEEP_LEARNING:
        return None
    try:
        # Using distilgpt2 for fast text generation
        pipe = pipeline("text-generation", model="distilgpt2", device_map="auto")
        return pipe
    except Exception:
        return None

def compile_linkedin_post(topic: str, keywords: list, tone: str, cta: str, generated_text: str = "") -> str:
    """Compiles a professional, engaging LinkedIn post."""
    emoji_map = {
        "Professional": ["💼", "📈", "🔍", "💡"],
        "Casual": ["👋", "✨", "🧠", "🎯"],
        "Excited": ["🚀", "🔥", "💥", "🥳"],
        "Analytical": ["📊", "🔬", "💡", "🧠"]
    }
    emojis = emoji_map.get(tone, ["✨", "💡"])
    
    hook_templates = [
        f"Have you ever thought about how {topic} is transforming our daily workflows? Here's what I've learned recently. {emojis[0]}",
        f"Let's talk about {topic}. It's a game-changer, and here is why: {emojis[1]}",
        f"Reflecting on {topic} today. The landscape is shifting faster than ever. {emojis[2]}"
    ]
    
    body_templates = [
        f"In my experience, focusing on {topic} requires keeping a few core principles in mind:\n\n"
        f"1️⃣ Adaptability - Staying agile is half the battle.\n"
        f"2️⃣ Collaboration - Tapping into collective intelligence.\n"
        f"3️⃣ Strategy - Aligning output with real-world goals.",
        
        f"Here are 3 quick takeaways on {topic} that you can implement starting today:\n\n"
        f"📌 Start small, validate early.\n"
        f"📌 Build with scale in mind.\n"
        f"📌 Don't forget to measure the analytics."
    ]
    
    hook = random.choice(hook_templates)
    body = random.choice(body_templates)
    
    if generated_text:
        body += f"\n\n🤖 **AI Insights:** {generated_text.strip()}"
        
    keywords_formatted = " ".join([f"#{kw.strip().replace(' ', '')}" for kw in keywords if kw])
    
    post = (
        f"{hook}\n\n"
        f"{body}\n\n"
        f"💡 Key takeaway: Success comes from continuous iteration.\n\n"
        f"👇 {cta}\n\n"
        f"{keywords_formatted} #Career #Innovation #Future"
    )
    return post

def compile_email(topic: str, keywords: list, tone: str, cta: str, generated_text: str = "") -> str:
    """Compiles a structured professional email."""
    subject_map = {
        "Professional": f"Proposal & Discussion: {topic.title()}",
        "Casual": f"Quick chat about {topic.lower()}",
        "Excited": f"Exciting updates on {topic.title()}! 🚀",
        "Analytical": f"Analysis / Next steps regarding {topic.title()}"
    }
    
    salutation = "Dear Team," if tone in ["Professional", "Analytical"] else "Hi everyone,"
    subject = subject_map.get(tone, f"Updates: {topic}")
    
    body_map = {
        "Professional": f"I am writing to share some thoughts on {topic}. "
                        f"As we navigate our upcoming goals, focusing on this area will be critical. "
                        f"I suggest we pay close attention to {', '.join(keywords) if keywords else 'our core objectives'}.",
                        
        "Casual":       f"Hope you are all doing well! Just wanted to share a quick update regarding {topic}. "
                        f"It looks like we are making solid progress, particularly around: {', '.join(keywords) if keywords else 'our key milestones'}.",
                        
        "Excited":      f"I have some awesome news to share about {topic}! "
                        f"Our latest review shows huge potential, especially when it comes to: {', '.join(keywords) if keywords else 'our new initiatives'}. Let's keep this momentum going!",
                        
        "Analytical":   f"Based on the latest reports for {topic}, I have compiled a brief assessment. "
                        f"Our primary metrics highlight opportunities in: {', '.join(keywords) if keywords else 'efficiency models'}."
    }
    
    body = body_map.get(tone, f"Regarding {topic}: let's coordinate on next steps.")
    
    if generated_text:
        body += f"\n\nAdditional details:\n{generated_text.strip()}"
        
    signoff = "Best regards,\n[Your Name]" if tone in ["Professional", "Analytical"] else "Cheers,\n[Your Name]"
    
    email = (
        f"📧 **Subject**: {subject}\n\n"
        f"{salutation}\n\n"
        f"{body}\n\n"
        f"Next Action: {cta}\n\n"
        f"{signoff}"
    )
    return email

def compile_blog(topic: str, keywords: list, tone: str, cta: str, generated_text: str = "") -> str:
    """Compiles a blog post outline and intro."""
    title = f"Demystifying {topic.title()}: A Modern Guide"
    intro = f"In today's fast-paced environment, {topic} has emerged as a cornerstone of growth and innovation. " \
            f"Whether you are an industry veteran or just getting started, understanding its core concepts is essential."
            
    if generated_text:
        intro += f" {generated_text.strip()}"
        
    subsections = [
        f"1. Why {topic.title()} Matters Now",
        f"2. Overcoming Core Challenges in {topic.title()}",
        f"3. Practical Applications & Best Practices"
    ]
    
    keywords_sentence = f"Specifically, topics like {', '.join(keywords)} represent critical areas of study." if keywords else ""
    
    blog = (
        f"✍️ **Blog Title**: {title}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"### 📝 Introduction\n{intro}\n\n"
        f"### 🔍 Key Concepts to Explore\n{keywords_sentence}\n\n"
        f"### 📋 Outline & Subheadings\n"
        f"📍 {subsections[0]}\n"
        f"   - Context and recent industry trends.\n\n"
        f"📍 {subsections[1]}\n"
        f"   - Common pitfalls and how to avoid them.\n\n"
        f"📍 {subsections[2]}\n"
        f"   - Actionable guidelines and scaling procedures.\n\n"
        f"### 💡 Conclusion\n"
        f"Ultimately, mastering {topic} is about matching standard practices with your unique business structure. "
        f"Stay curious and keep experimenting.\n\n"
        f"👇 **Call to Action**: {cta}"
    )
    return blog

def compile_social_caption(topic: str, keywords: list, tone: str, cta: str, generated_text: str = "") -> str:
    """Compiles a snappy social media caption."""
    hook_map = {
        "Professional": f"Setting goals for {topic} today. 📈",
        "Casual": f"Current mood: figuring out {topic}. ☕",
        "Excited": f"Absolutely hyped about {topic}! Let's go! 🔥",
        "Analytical": f"Let's break down the metrics of {topic}. 📊"
    }
    
    hook = hook_map.get(tone, f"Focusing on {topic} today.")
    body = generated_text[:120].strip() if generated_text else f"Building things, testing setups, and focusing on {topic}."
    
    kw_tags = " ".join([f"#{kw.strip().replace(' ', '')}" for kw in keywords if kw])
    
    caption = (
        f"{hook}\n\n"
        f"✨ {body}\n\n"
        f"👉 {cta}\n\n"
        f"{kw_tags} #growth #development #hustle"
    )
    return caption

def run_content_gen_module(username: str):
    """Renders the AI Content Generator UI."""
    st.markdown("<h2 class='gradient-subheader'>✍️ AI Content Generator</h2>", unsafe_allow_html=True)
    st.write("Generate blogs, emails, LinkedIn posts, or captions based on customizable templates.")
    
    # Engine Mode indicator
    generator_pipe = load_generator_pipeline()
    if generator_pipe is not None:
        st.markdown("<span class='engine-badge dl'>Deep Learning (DistilGPT2) Enabled</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span class='engine-badge hybrid'>Hybrid-Local Engine (Template-Driven compiler)</span>", unsafe_allow_html=True)
        
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    
    # Inputs
    col1, col2 = st.columns(2)
    with col1:
        content_type = st.selectbox(
            "Select Content Format:",
            ["LinkedIn Post", "Professional Email", "Blog Outline/Draft", "Social Caption"]
        )
        topic = st.text_input("Enter Topic/Subject:", placeholder="e.g. AI Automation, Remote Work, Team Leadership")
        cta = st.text_input("Call to Action (CTA):", placeholder="e.g. Share your thoughts below, DM for details, read the link")
        
    with col2:
        tone = st.selectbox("Select Writing Tone:", ["Professional", "Casual", "Excited", "Analytical"])
        keywords_input = st.text_input("Keywords (comma separated):", placeholder="e.g. productivity, tech, scaling")
        
    # Process keywords
    keywords_list = [k.strip() for k in keywords_input.split(",") if k.strip()]
    
    if st.button("🚀 Generate Content"):
        if not topic.strip():
            st.warning("⚠️ Please specify a topic before generating.")
        else:
            with st.spinner("Drafting content and polishing format..."):
                # Log activity
                log_activity(username, "Content Gen", "generate_content", f"Type: {content_type}, Topic: {topic}")
                
                # Execute generation if model exists
                gen_text = ""
                if generator_pipe is not None:
                    try:
                        prompt = f"Write about {topic} in a {tone.lower()} tone: "
                        res = generator_pipe(prompt, max_length=60, num_return_sequences=1)
                        gen_text = res[0]['generated_text'].replace(prompt, '').strip()
                    except Exception:
                        pass
                
                # Compile using appropriate layout compiler
                if content_type == "LinkedIn Post":
                    output = compile_linkedin_post(topic, keywords_list, tone, cta, gen_text)
                elif content_type == "Professional Email":
                    output = compile_email(topic, keywords_list, tone, cta, gen_text)
                elif content_type == "Blog Outline/Draft":
                    output = compile_blog(topic, keywords_list, tone, cta, gen_text)
                else:
                    output = compile_social_caption(topic, keywords_list, tone, cta, gen_text)
                    
                # Display output
                st.markdown("### 📋 Generated Copy")
                st.text_area("Your Generated Content (Editable):", value=output, height=300)
                
                st.download_button(
                    label="💾 Download Copy as TXT",
                    data=output,
                    file_name="generated_copy.txt",
                    mime="text/plain"
                )
                
    st.markdown("</div>", unsafe_allow_html=True)
