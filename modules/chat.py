import streamlit as st
import time
from database import log_activity

# Check deep learning library status
try:
    import torch
    from transformers import pipeline
    HAS_DEEP_LEARNING = True
except ImportError:
    HAS_DEEP_LEARNING = False

@st.cache_resource
def load_chat_pipeline():
    """Loads a lightweight Hugging Face conversation pipeline if DL libraries are present."""
    if not HAS_DEEP_LEARNING:
        return None
    try:
        # Use gpt2 as a lightweight text-generation fallback
        pipe = pipeline("text-generation", model="gpt2", device_map="auto")
        return pipe
    except Exception:
        return None

def generate_simulated_reply(prompt: str) -> str:
    """Provides conversational responses locally using pattern matching."""
    text = prompt.lower().strip()
    
    # Matching rules
    if any(k in text for k in ["hello", "hi", "hey", "greetings"]):
        return "Hello! I am your AI Chat Assistant. How can I assist you today? You can ask me about coding, analytics, or check out our other modules!"
    
    elif any(k in text for k in ["code", "program", "python", "streamlit"]):
        return (
            "Here is a sample Streamlit snippet to get you started:\n\n"
            "```python\n"
            "import streamlit as st\n"
            "import pandas as pd\n\n"
            "st.title('Welcome to Streamlit!')\n"
            "df = pd.DataFrame({'Metric': ['A', 'B'], 'Value': [10, 20]})\n"
            "st.bar_chart(df.set_index('Metric'))\n"
            "```\n\n"
            "Let me know if you want me to write code for other scenarios!"
        )
    
    elif any(k in text for k in ["dataset", "data"]):
        return (
            "To view training and testing datasets, please check `dataset/readme.md` in the workspace. "
            "For active data testing, you can upload images to the Classifier, or PDF files to the Resume Analyzer!"
        )
        
    elif any(k in text for k in ["sentiment", "opinion", "review"]):
        return "I can analyze sentiment in real-time! Choose 'Sentiment Analysis' from the navigation panel to enter custom texts and view polarity dashboards."
        
    elif any(k in text for k in ["resume", "cv", "job", "career", "ats"]):
        return "Try out the **Resume Analyzer**! It parses resumes in PDF format, calculates ATS matching percentages, and lists missing skills."
        
    elif any(k in text for k in ["creator", "content", "generator", "linkedin", "blog"]):
        return "You can use the **AI Content Generator** module to draft blogs, emails, and social media posts in multiple styles (Professional, Creative, etc.)."
        
    elif any(k in text for k in ["database", "sqlite", "auth", "analytics"]):
        return "We use a local SQLite database (`platform.db`) to store user accounts securely and log activity logs to populate our dashboard analytics charts!"
        
    else:
        words = [w for w in text.split() if len(w) > 4]
        subject = f"'{words[0]}'" if words else "your question"
        return (
            f"That is an interesting topic concerning {subject}. "
            "Since I am currently running in local Hybrid-Local mode, my conversational responses are based on rule templates. "
            "Installing `torch` and `transformers` will allow me to run full deep-learning text generators directly on your device."
        )

def run_chat_module(username: str):
    """Renders the AI Chat Assistant UI."""
    st.markdown("<h2 class='gradient-subheader'>💬 AI Chat Assistant</h2>", unsafe_allow_html=True)
    st.write("Ask questions and interact with our language assistant.")
    
    # Engine Mode indicator
    pipe = load_chat_pipeline()
    if pipe is not None:
        st.markdown("<span class='engine-badge dl'>Deep Learning (GPT-2) Enabled</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span class='engine-badge hybrid'>Hybrid-Local Engine (Simulated)</span>", unsafe_allow_html=True)
    
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    
    # Initialize history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        
    # Render chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
    # Input box
    if prompt := st.chat_input("What is on your mind?"):
        # Display user question
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        # Log to Database
        log_activity(username, "AI Chat", "send_message", f"Length: {len(prompt)}")
        
        # Generate and show reply
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Retrieve from Pipeline or Fallback
            if pipe is not None:
                try:
                    res = pipe(prompt, max_length=50, num_return_sequences=1)
                    reply = res[0]['generated_text'].replace(prompt, '').strip()
                    if not reply:
                        reply = "I completed the prompt but have nothing to add."
                except Exception:
                    reply = generate_simulated_reply(prompt)
            else:
                reply = generate_simulated_reply(prompt)
                
            # Simulate typing animation
            for chunk in reply.split(' '):
                full_response += chunk + ' '
                time.sleep(0.04)
                message_placeholder.markdown(full_response + "▌")
            message_placeholder.markdown(full_response)
            
        st.session_state.chat_history.append({"role": "assistant", "content": full_response})
        
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Clear button
    if st.button("🧹 Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()
