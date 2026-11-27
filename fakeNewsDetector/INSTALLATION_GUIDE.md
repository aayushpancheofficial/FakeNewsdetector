# Installation & System Setup Guide

This guide details the step-by-step installation instructions for deploying the **AI-Powered Fake News Detection System** on Linux, macOS, and Windows operating systems.

---

## 📋 Prerequisites

Ensure the following software packages are installed on your environment:
- **Python 3.9+**
- **pip** (Python package installer)
- **Git** (optional, for code retrieval)
- Modern web browser (Google Chrome, Mozilla Firefox, Microsoft Edge)

---

## 🛠️ Step-by-Step Installation

### Step 1: Environment Setup & Virtual Environment

Open a terminal or command prompt and navigate to the project directory:

```bash
cd /path/to/fakeNewsDetector
```

Create and activate a virtual environment:

**Linux / macOS**:
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

---

### Step 2: Install Required Dependencies

Run `pip` to install all backend, machine learning, and NLP libraries:

```bash
pip install -r requirements.txt
```

---

### Step 3: Train Machine Learning Model & Initialize Database

Execute the training script to prepare the dataset, train all 4 classification algorithms, export confusion matrices, and generate pre-trained binary artifacts (`model.joblib` and `vectorizer.joblib`):

```bash
python train_model.py
```

*Expected Output*:
```
Database schema initialized successfully.
Starting Machine Learning Training Pipeline...
Loaded dataset with 1200 records.
Cleaning text data...
Extracting features using TF-IDF Vectorizer...
--- Model Evaluation Results ---
Algorithm: Logistic Regression | Accuracy: 98.33%
Algorithm: Naive Bayes | Accuracy: 95.83%
Algorithm: Support Vector Machine | Accuracy: 97.92%
Algorithm: Random Forest | Accuracy: 96.67%
Saved primary Logistic Regression model & TF-IDF Vectorizer to model/
```

---

### Step 4: Launch the Web Application

Start the Flask development server:

```bash
python app.py
```

The application will initialize at `http://127.0.0.1:5000/`.

---

## 🔒 Security Configuration Checklist

- [x] Change the default `SECRET_KEY` in `app.py` before production deployment.
- [x] Ensure SQLite database file (`database/database.db`) has restricted read/write permissions.
- [x] Verify that text file uploads are strictly validated for `.txt` extensions.
