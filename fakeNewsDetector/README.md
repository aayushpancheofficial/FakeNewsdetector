# AI-Powered Fake News Detection System Using Machine Learning

TruthGuard AI is a full-stack, machine learning-driven web application designed to classify news articles as **Fake** or **Real** with dynamic confidence scoring, probability visualizations, and complete prediction logs.

---

## 🌟 Key Features

1. **User Authentication & RBAC**:
   - Secure Registration, Login, Logout with password hashing (`Werkzeug PBKDF2/SHA256`).
   - Role-Based Access Control (Admin and Regular User roles).

2. **AI & Machine Learning Engine**:
   - Natural Language Processing (NLP) pipeline: Text cleaning, lowercase conversion, URL/punctuation/number removal, NLTK stopword filtering, and Lemmatization.
   - Vectorization: TF-IDF Vectorizer with unigram/bigram feature extraction.
   - Algorithms compared: **Logistic Regression**, **Multinomial Naive Bayes**, **Support Vector Machine (LinearSVC)**, and **Random Forest**.

3. **News and Media Analysis**:
   - Paste news text or upload `.txt` articles for language-pattern classification.
   - Upload PNG/JPG/WEBP/GIF images or MP4/MOV/AVI/MKV/WEBM videos for basic file-property inspection.
   - Media results are **Unverified**. File metadata and a successful decode cannot establish whether media is authentic or AI-generated. OpenCV (`pip install opencv-python-headless`) enables additional video properties.
   - Text scores describe similarity to patterns in the training data; they do not verify claims.

4. **Analytics Dashboard & Admin Panel**:
   - Chart.js statistical visualizations (prediction timeline, classification ratio, algorithm metrics comparison).
   - User account management, role toggling, and audit log tracking.

---

## 📂 Project Structure

```
fakeNewsDetector/
├── app.py                     # Main Flask web application server
├── train_model.py             # Machine learning pipeline training & evaluation script
├── requirements.txt           # Required Python packages
├── README.md                  # System overview and quickstart guide
├── INSTALLATION_GUIDE.md      # Detailed step-by-step setup manual
├── USER_MANUAL.md            # Comprehensive user guide
├── TEST_CASES.md              # Test execution suite and results
├── PROJECT_REPORT.md          # 18-Chapter B.Tech Vocational Training Academic Report
├── dataset/
│   ├── prepare_dataset.py     # Dataset generator and converter
│   ├── Fake.csv               # Kaggle-style Fake news dataset
│   ├── True.csv               # Kaggle-style True news dataset
│   └── news_dataset.csv       # Merged training dataset
├── model/
│   ├── model.joblib           # Trained Logistic Regression model artifact
│   ├── vectorizer.joblib      # Fitted TF-IDF Vectorizer artifact
│   └── model_metrics.json     # Saved evaluation metrics JSON
├── database/
│   ├── schema.sql             # SQLite database table definitions
│   ├── db.py                  # Database connection and helper functions
│   └── database.db            # Active SQLite database file
├── static/
│   ├── css/style.css          # Glassmorphism dark mode styles
│   └── js/main.js             # Theme toggle & UI scripts
├── templates/
│   ├── base.html              # Core layout with sidebar & dark mode
│   ├── login.html             # Login view
│   ├── register.html          # Registration view
│   ├── dashboard.html         # Main stats & Chart.js dashboard
│   ├── predict.html           # Article classification form & results
│   ├── history.html           # Log history data table & modals
│   ├── admin.html             # Administrator panel
│   └── model_info.html        # ML algorithm benchmark page
└── uploads/                   # Temporary directory for text uploads
```

---

## ⚡ Quickstart Setup

1. **Clone/Navigate to Project Folder**:
   ```bash
   cd fakeNewsDetector
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Train Machine Learning Model & Initialize Database**:
   ```bash
   python train_model.py
   ```

4. **Run the Flask Web Application**:
   ```bash
   python app.py
   ```

5. **Access the Web Interface**:
   Open browser at `http://127.0.0.1:5000`

   **Default Admin Credentials**:
   - Username: `admin`
   - Password: `Admin@123`

   **Default User Credentials**:
   - Username: `demouser`
   - Password: `Demo@123`

---

## 📜 License & Credits

### Interpreting results

The bundled model is trained on a small, older dataset and can learn source or writing-style shortcuts. Its reported evaluation is not evidence of real-world fact-checking accuracy. Always compare important claims with multiple independent, reliable sources. Image/video uploads currently receive technical inspection only; no deepfake or provenance model is included.

Developed for Vocational Training and B.Tech Academic Project Submissions. Built with Python, Flask, Scikit-learn, NLTK, SQLite, and Bootstrap 5.
