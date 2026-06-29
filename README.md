# ⚡ AI Multi-Tool Platform

A premium, modular AI Multi-Tool Suite built with Python and Streamlit. The application features user authentication, query log tracing, and a glassmorphism dark-themed dashboard.

The platform employs a **Hybrid Engine Architecture** to load deep learning models (PyTorch/TensorFlow/Transformers) if available, or fall back to high-performance local alternatives (Scikit-Learn & NLTK) to guarantee out-of-the-box execution.

---

## 🚀 Key Modules
1. **💬 AI Chat Assistant**: Interactive terminal with conversation memory.
2. **📝 Text Summarizer**: Short/medium/long summary condenser using Scikit-Learn TF-IDF.
3. **📊 Sentiment Analysis**: Single text and batch processing with interactive Plotly dashboards.
4. **🖼️ Image Classification**: Real-time object tagging and K-Means dominant color analysis.
5. **📄 Resume Analyzer**: Scans PDF resume files, scores ATS layout, and identifies skill gaps.
6. **✍️ AI Content Generator**: Compiles blogs, emails, LinkedIn posts, and captions for custom tones.

---

## 🛠️ Local Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Ponarasu-21/AI-Multi-Tool-Platform.git
   cd AI-Multi-Tool-Platform
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *(Optional: Install `torch`, `tensorflow`, and `transformers` for deep learning support).*

3. **Run the App**:
   ```bash
   streamlit run app.py
   ```
   Open **http://localhost:8501** in your browser.

---

## 🌐 Streamlit Cloud Deployment

1. Push this code to your GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and log in with GitHub.
3. Click **New app**, select this repository, set the main file path to `app.py`, and click **Deploy**.
