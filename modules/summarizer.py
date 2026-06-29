import streamlit as st
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from database import log_activity

# Check deep learning status
try:
    import torch
    from transformers import pipeline
    HAS_DEEP_LEARNING = True
except ImportError:
    HAS_DEEP_LEARNING = False

@st.cache_resource
def load_summarizer_pipeline():
    """Loads a lightweight HF summarizer if deep learning is supported."""
    if not HAS_DEEP_LEARNING:
        return None
    try:
        # sshleifer/distilbart-cnn-12-6 is a lightweight summarization model
        pipe = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6", device_map="auto")
        return pipe
    except Exception:
        return None

def nltk_download_if_needed():
    """Attempts to download nltk data if needed."""
    try:
        import nltk
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)
    except ImportError:
        pass

def split_into_sentences(text: str) -> list[str]:
    """Splits a document into sentences using NLTK or regex as fallback."""
    try:
        import nltk
        nltk_download_if_needed()
        return nltk.sent_tokenize(text)
    except Exception:
        # Regex-based backup sentence splitter
        sentence_end = re.compile(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s')
        return [s.strip() for s in sentence_end.split(text) if s.strip()]

def tfidf_summarize(text: str, target_sentences: int) -> str:
    """Performs extractive text summarization using Scikit-Learn TF-IDF scoring."""
    sentences = split_into_sentences(text)
    if len(sentences) <= target_sentences:
        return text
        
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(sentences)
        
        # Score sentences by summing their term weights
        sentence_scores = np.asarray(tfidf_matrix.sum(axis=1)).ravel()
        
        # Identify top indices and keep chronological sequence
        top_indices = np.argsort(sentence_scores)[-target_sentences:]
        top_indices.sort()
        
        summary_sentences = [sentences[idx] for idx in top_indices]
        return " ".join(summary_sentences)
    except Exception:
        # Simple heading-sentence fallback
        return " ".join(sentences[:target_sentences])

def run_summarizer_module(username: str):
    """Renders the Text Summarizer UI."""
    st.markdown("<h2 class='gradient-subheader'>📝 AI Text Summarizer</h2>", unsafe_allow_html=True)
    st.write("Condense long articles, reports, or logs into clean, structured summaries.")
    
    # Engine Mode indicator
    pipe = load_summarizer_pipeline()
    if pipe is not None:
        st.markdown("<span class='engine-badge dl'>Deep Learning (DistilBART) Enabled</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span class='engine-badge hybrid'>Hybrid-Local Engine (TF-IDF Scikit-Learn)</span>", unsafe_allow_html=True)
        
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    
    # Text input area
    text_input = st.text_area("Paste your long text here:", height=250, 
                              placeholder="Enter text (e.g., article, essay, notes, logs)...")
    
    # Summary configuration
    col1, col2 = st.columns(2)
    with col1:
        summary_length = st.select_slider(
            "Select Summary Detail level:",
            options=["Short (Concise)", "Medium (Balanced)", "Long (Detailed)"]
        )
    with col2:
        word_count = len(text_input.split()) if text_input else 0
        st.metric(label="Original Word Count", value=word_count)
        
    # Map detail level to sentence targets
    sentence_map = {
        "Short (Concise)": 2,
        "Medium (Balanced)": 4,
        "Long (Detailed)": 7
    }
    target_sentences = sentence_map[summary_length]
    
    if st.button("✨ Generate Summary"):
        if not text_input.strip():
            st.warning("⚠️ Please enter some text before generating.")
        else:
            with st.spinner("Processing text and extracting main points..."):
                # Database activity log
                log_activity(username, "Summarizer", "summarize", f"Chars: {len(text_input)}, Level: {summary_length}")
                
                # Execution
                if pipe is not None:
                    try:
                        # Max length bounds
                        min_len = 30
                        max_len = 150
                        if summary_length == "Short (Concise)":
                            max_len = 60
                        elif summary_length == "Long (Detailed)":
                            max_len = 250
                            min_len = 80
                            
                        # Pipeline execution
                        # Ensure we crop the input so the model doesn't blow up (DistilBART has max 1024 tokens)
                        res = pipe(text_input[:3000], max_length=max_len, min_length=min_len, do_sample=False)
                        summary_text = res[0]['summary_text']
                    except Exception as e:
                        # TF-IDF Fallback if DL runs out of memory or crashes
                        summary_text = tfidf_summarize(text_input, target_sentences)
                else:
                    summary_text = tfidf_summarize(text_input, target_sentences)
                
                # Display output
                st.markdown("### 📋 Generated Summary")
                st.info(summary_text)
                
                # Statistics comparison
                sum_word_count = len(summary_text.split())
                reduction = ((word_count - sum_word_count) / word_count * 100) if word_count > 0 else 0
                
                st.write(f"📊 **Summary Word Count**: {sum_word_count} | **Compression Ratio**: {reduction:.1f}% reduction")
                
                st.download_button(
                    label="💾 Download Summary as TXT",
                    data=summary_text,
                    file_name="summary.txt",
                    mime="text/plain"
                )
                
    st.markdown("</div>", unsafe_allow_html=True)
