import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database import log_activity

# Check deep learning status
try:
    import torch
    from transformers import pipeline
    HAS_DEEP_LEARNING = True
except ImportError:
    HAS_DEEP_LEARNING = False

@st.cache_resource
def load_hf_sentiment_pipeline():
    """Loads default HF sentiment analysis pipeline if deep learning is enabled."""
    if not HAS_DEEP_LEARNING:
        return None
    try:
        # Defaults to distilbert-base-uncased-finetuned-sst-2-english
        return pipeline("sentiment-analysis")
    except Exception:
        return None

def download_nltk_lexicon():
    """Downloads NLTK VADER lexicon file if not present."""
    try:
        import nltk
        try:
            nltk.data.find('sentiment/vader_lexicon.zip')
        except LookupError:
            nltk.download('vader_lexicon', quiet=True)
    except Exception:
        pass

def run_local_vader_analysis(text: str) -> dict:
    """Performs VADER Sentiment analysis, extracting 3 classes and scores."""
    download_nltk_lexicon()
    try:
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        sia = SentimentIntensityAnalyzer()
        scores = sia.polarity_scores(text)
        
        pos = scores['pos']
        neg = scores['neg']
        neu = scores['neu']
        compound = scores['compound']
        
        # Decide label based on compound score
        if compound >= 0.05:
            label = "Positive"
            confidence = (compound + 1.0) / 2.0
        elif compound <= -0.05:
            label = "Negative"
            confidence = (abs(compound) + 1.0) / 2.0
        else:
            label = "Neutral"
            confidence = 1.0 - abs(compound)
            
        return {
            "label": label,
            "confidence": confidence,
            "scores": {"Positive": pos, "Neutral": neu, "Negative": neg},
            "compound": compound
        }
    except Exception:
        # Fallback dict
        return {
            "label": "Neutral",
            "confidence": 0.5,
            "scores": {"Positive": 0.33, "Neutral": 0.34, "Negative": 0.33},
            "compound": 0.0
        }

def run_sentiment_module(username: str):
    """Renders the Sentiment Analysis UI."""
    st.markdown("<h2 class='gradient-subheader'>📊 Sentiment Analysis</h2>", unsafe_allow_html=True)
    st.write("Detect and visualize customer feedback, tweets, or document sentiments.")
    
    # Engine Mode indicator
    hf_pipeline = load_hf_sentiment_pipeline()
    if hf_pipeline is not None:
        st.markdown("<span class='engine-badge dl'>Deep Learning + NLTK VADER Enabled</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span class='engine-badge hybrid'>Hybrid-Local Engine (NLTK VADER Lexicon)</span>", unsafe_allow_html=True)
        
    # App UI tabs
    tab1, tab2 = st.tabs(["🔍 Single Text Analysis", "📁 Bulk Batch Analysis"])
    
    with tab1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        text_input = st.text_area("Enter a statement or paragraph to analyze:", height=100,
                                  placeholder="Type something here (e.g. 'This product is fantastic! Best purchase I have made in years.')...")
        
        if st.button("Analyze Sentiment"):
            if not text_input.strip():
                st.warning("⚠️ Please input text to analyze.")
            else:
                with st.spinner("Analyzing text sentiment..."):
                    # Log activity
                    log_activity(username, "Sentiment", "analyze_single", f"Chars: {len(text_input)}")
                    
                    # Fetch analysis
                    vader_res = run_local_vader_analysis(text_input)
                    
                    # Display results
                    label = vader_res["label"]
                    confidence = vader_res["confidence"]
                    scores = vader_res["scores"]
                    
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        st.markdown("### 🏷️ Primary Classification")
                        
                        # Color coding based on sentiment
                        color = "#34d399" if label == "Positive" else ("#f87171" if label == "Negative" else "#94a3b8")
                        st.markdown(f"<div style='font-size:2.5rem; font-weight:800; color:{color};'>{label}</div>", unsafe_allow_html=True)
                        st.markdown(f"**Confidence Score**: `{confidence*100:.1f}%`")
                        st.markdown(f"**Compound Rating**: `{vader_res['compound']:.4f}`")
                    
                    with col2:
                        st.markdown("### 📈 Polarity Breakdown")
                        df_scores = pd.DataFrame({
                            "Sentiment": list(scores.keys()),
                            "Score": list(scores.values())
                        })
                        
                        fig = px.bar(df_scores, x="Sentiment", y="Score", color="Sentiment",
                                     color_discrete_map={"Positive": "#10b981", "Neutral": "#64748b", "Negative": "#ef4444"},
                                     text_auto=".2f", height=200)
                        fig.update_layout(showlegend=False, margin=dict(l=20, r=20, t=10, b=10),
                                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                          font_color="#f3f4f6")
                        fig.update_yaxes(gridcolor="rgba(255,255,255,0.05)")
                        st.plotly_chart(fig, use_container_width=True)
                        
                    # Extra verification if deep learning exists
                    if hf_pipeline is not None:
                        try:
                            hf_res = hf_pipeline(text_input)[0]
                            st.info(f"🤖 **Deep Learning Verification**: Label: `{hf_res['label']}` (Conf: `{hf_res['score']*100:.1f}%`)")
                        except Exception:
                            pass
        st.markdown("</div>", unsafe_allow_html=True)
        
    with tab2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.write("Upload multiple statements (one per line) to process in batch.")
        
        batch_input = st.text_area("Paste list of reviews/sentences (one sentence per line):", height=150,
                                   placeholder="Sentence 1\nSentence 2\nSentence 3...")
        
        if st.button("Process Batch"):
            lines = [line.strip() for line in batch_input.split("\n") if line.strip()]
            
            if not lines:
                st.warning("⚠️ Please provide at least one sentence.")
            else:
                with st.spinner(f"Analyzing {len(lines)} sentences..."):
                    # Log activity
                    log_activity(username, "Sentiment", "analyze_batch", f"Count: {len(lines)}")
                    
                    results = []
                    for line in lines:
                        res = run_local_vader_analysis(line)
                        results.append({
                            "Text": line,
                            "Sentiment": res["label"],
                            "Confidence": round(res["confidence"] * 100, 1),
                            "Compound": round(res["compound"], 3)
                        })
                        
                    df_results = pd.DataFrame(results)
                    
                    st.markdown("### 📋 Results Summary")
                    st.dataframe(df_results, use_container_width=True)
                    
                    # Visualizations
                    c1, c2 = st.columns(2)
                    with c1:
                        st.write("📊 **Distribution (Pie Chart)**")
                        counts = df_results["Sentiment"].value_counts().reset_index()
                        counts.columns = ["Sentiment", "Count"]
                        
                        fig_pie = px.pie(counts, values="Count", names="Sentiment",
                                         color="Sentiment",
                                         color_discrete_map={"Positive": "#10b981", "Neutral": "#64748b", "Negative": "#ef4444"},
                                         hole=0.4, height=250)
                        fig_pie.update_layout(margin=dict(l=10, r=10, t=10, b=10),
                                              paper_bgcolor="rgba(0,0,0,0)", font_color="#f3f4f6")
                        st.plotly_chart(fig_pie, use_container_width=True)
                        
                    with c2:
                        st.write("📈 **Average Sentiment Compounds**")
                        avg_comp = df_results.groupby("Sentiment")["Compound"].mean().reset_index()
                        
                        fig_bar = px.bar(avg_comp, x="Sentiment", y="Compound", color="Sentiment",
                                         color_discrete_map={"Positive": "#10b981", "Neutral": "#64748b", "Negative": "#ef4444"},
                                         height=250)
                        fig_bar.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
                                              paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                              font_color="#f3f4f6")
                        st.plotly_chart(fig_bar, use_container_width=True)
                        
                    st.download_button(
                        label="💾 Download Batch Analysis CSV",
                        data=df_results.to_csv(index=False).encode('utf-8'),
                        file_name="sentiment_batch_results.csv",
                        mime="text/csv"
                    )
        st.markdown("</div>", unsafe_allow_html=True)
