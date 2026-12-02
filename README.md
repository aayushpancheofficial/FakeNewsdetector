# FakeNewsdetector
<p align="center">
  <img src="YOUR_BANNER_IMAGE_URL_HERE" alt="Fake News Detector Banner" width="650" />
</p>

## 📰 Fake News Detector

| | |
| :--- | :--- |
| **Title Project** | Fake News Detector |
| **GitHub Repo** | https://github.com/aayushpancheofficial/FakeNewsdetector |
| **Live Link** | Not Available |
| **Summary** | An NLP and Machine Learning-powered web application that analyzes news articles and headlines to classify them as **Real** or **Fake** with confidence scores. |
| **Status** | `In Progress` |

---

## 📌 Project Overview

| Aspect | Description |
| :--- | :--- |
| **Problem Statement** | Rapid spread of misinformation and unverified headlines across digital media platforms makes manual fact-checking slow and unreliable. |
| **Core Objective** | Build an automated text-classification pipeline using Natural Language Processing (NLP) to detect deceptive linguistic patterns in news articles. |
| **Target Users** | Everyday readers, journalists, researchers, and content moderators verifying news authenticity. |

---

## 🏗️ System Architecture & Tech Stack

| Layer | Tech Stack | Key Responsibilities |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript / React | Clean input interface for pasting news text/URLs and displaying prediction results with confidence meters. |
| **Backend** | Python, Flask / FastAPI | REST API endpoints to preprocess incoming text, load the serialized ML model, and return classification predictions. |
| **ML & NLP** | Scikit-Learn, NLTK / SpaCy, Pandas | Text cleaning (tokenization, stopword removal, lemmatization), `TF-IDF` vectorization, and binary classification. |

---

## ⚙️ Machine Learning Pipeline

| Step | Process | Details |
| :--- | :--- | :--- |
| **1. Data Preprocessing** | Text Normalization | Lowercasing, punctuation/URL removal, stopword filtering, and stemming/lemmatization. |
| **2. Feature Extraction** | `TF-IDF` Vectorizer | Converts cleaned text into numerical feature vectors capturing n-gram importance. |
| **3. Model Training** | Supervised Classification | Trained and evaluated using **Passive Aggressive Classifier**, **Logistic Regression**, and **Naive Bayes**. |
| **4. Inference** | Real
