# ⚡ AI Multi-Tool Platform

A premium, full-stack AI Multi-Tool Platform built using Python and Streamlit. The application integrates an SQLite database for user authentication and usage analytics logging, wrapped in a modern, responsive **Glassmorphism dark theme** UI.

The platform is designed with a **Hybrid Engine Architecture** to run deep-learning pipelines where PyTorch/TensorFlow are present, while automatically providing highly optimized local alternatives (Scikit-Learn algorithms & lexical NLTK tokenizers) to guarantee immediate execution in any Python environment.

---

## 🚀 Key Features

### 1. Secure Authentication & Profile System
* **User Registration & Login**: Account management with secure password hashing (`hashlib.pbkdf2_hmac` SHA-256 with unique salting).
* **Session Management**: Secure, stateful sessions tracking active login tokens across operations.
* **Profile Customization**: Manage names, contact emails, and personal bios.

### 2. Interactive Analytics Dashboard
* **Dynamic Metric Cards**: Track total operations, favorite tool, account age, and registration trends.
* **Usage Graphs**: Dynamic Plotly horizontal bar charts displaying user specific tools metrics and a line chart of global query actions.
* **Audit Logs**: Tabular output of the latest 5 user operations for transaction history tracking.

### 3. The 6 Intelligent Modules
* **💬 AI Chat Assistant (Module 1)**: Interactive conversation terminal using Streamlit chat interface. Operates on Hugging Face generative pipelines (GPT-2) when available, falling back to a structured rule-matching parser.
* **📝 Text Summarizer (Module 2)**: Condenses long documents with a length-adjustment detail slider. Backed by DistilBART or a local extractive **Scikit-Learn TF-IDF ranking algorithm**.
* **📊 Sentiment Analysis (Module 3)**: Detects positive, negative, and neutral sentiments with confidence percentage. Includes single inputs and batch processing inputs with Plotly donut charts.
* **🖼️ Image Classification (Module 4)**: Classifies uploaded images (PNG/JPG). Uses pre-trained Keras MobileNetV2 or extracts dominant colors using **Scikit-Learn K-Means Clustering** with interactive hex-swatch graphs.
* **📄 Resume Analyzer (Module 5)**: Parses PDF resumes using `pypdf`. Computes ATS score based on structural sections, contact links, formatting, and matches skills against target job roles (e.g. Software Engineer, Data Scientist, Web Dev, DevOps, PM) with career alignment recommendations.
* **✍️ AI Content Generator (Module 6)**: Generates LinkedIn posts, blogs outlines, emails, and captions based on customized tones (Professional, Casual, Excited, Analytical), keywords, and calls to action.

---

## 📂 Project Structure

```
AI Multi-Tool Platform/
├── app.py                      # Main Streamlit router, auth forms & dashboard
├── database.py                 # SQLite CRUD, password verification, & analytics
├── requirements.txt            # Python dependencies (pip packages)
├── README.md                   # Complete developer guide (this file)
├── assets/
│   └── style.css               # Styling definitions & CSS glassmorphism overrides
├── dataset/
│   └── readme.md               # Guide to open-source ML training datasets
└── modules/
    ├── __init__.py             # Packages declaration
    ├── chat.py                 # Chat Assistant module
    ├── summarizer.py           # Summarizer module
    ├── sentiment.py            # Sentiment Analysis module
    ├── classifier.py           # Image Classifier module
    ├── resume.py               # Resume Analyzer module
    └── content_gen.py          # Content Generator module
```

---

## 🛠️ Local Installation

Follow these steps to run the application locally:

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/ai-multi-tool-platform.git
cd ai-multi-tool-platform
```

### 2. Set Up a Virtual Environment (Optional but recommended)
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*Note: To run the platform with deep-learning pipelines (TensorFlow/PyTorch/Transformers), install them manually if compatible with your environment:*
```bash
pip install torch tensorflow transformers
```

### 4. Run the Application
```bash
streamlit run app.py
```
The application will spin up a local server and launch automatically in your default browser at `http://localhost:8501`.

---

## 🌐 Streamlit Cloud Deployment Instructions

To share this multi-tool platform on the web:

1. **Push your code to GitHub**: Create a repository and commit all workspace directories (ensure your `.gitignore` excludes your local databases or virtual environments, i.e., `*.db` and `venv/`).
2. **Access Streamlit Community Cloud**:
   * Navigate to [share.streamlit.io](https://share.streamlit.io/) and log in with your GitHub account.
   * Click **New app**.
3. **Select Repository details**:
   * Select your repository, branch (`main`), and set the main file path to `app.py`.
4. **Deploy**:
   * Click **Deploy**. Streamlit Cloud will parse `requirements.txt`, install python environments, build SQLite tables, and set up your active web application!

---

## 📝 Sample LinkedIn Post for Project Showcase

Use this copy to showcase your platform to your professional network:

```markdown
🚀 Excited to share my latest project: The AI Multi-Tool Platform! ⚡

I built a full-stack, responsive AI portal using Python, Streamlit, and SQLite. The application features a custom glassmorphism dark mode UI, secure authentication, and a complete analytics dashboard tracking query statistics in real time.

What does the platform do? 
1️⃣ AI Chat Assistant - Interactive conversational helper.
2️⃣ Text Summarizer - Condenses documents using Scikit-Learn TF-IDF extraction.
3️⃣ Sentiment Analyzer - Scans customer reviews in bulk with Plotly dashboards.
4️⃣ Image Classifier - Uses MobileNetV2 & K-Means clustering for color histograms.
5️⃣ ATS Resume Scanner - Parses PDFs, mines skills, and scores careers alignment.
6️⃣ Content Generator - Drafts blogs, emails, and posts based on custom tones.

Built with a hybrid fallback architecture, it runs lightweight machine learning algorithms locally, ensuring high performance even in resource-constrained environments.

Check out the repo here: https://github.com/Ponarasu-21/AI-Multi-Tool-Platform 💻
Let me know what you think! 🧑‍💻

#Python #MachineLearning #DataScience #Streamlit #NLP #DevOps #FullStack #AI
```
