# System Testing & Test Cases Document

This document outlines the software testing suite executed for the **AI-Powered Fake News Detection System**, covering functional, integration, security, and machine learning model validation tests.

---

## 🧪 1. Functional Test Suite

| Test Case ID | Feature / Module | Test Objective | Input Data | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Registration | Validate new user account creation | Username: `testuser`, Email: `test@ai.com`, Pass: `Pass123!` | User account created and redirected to login page | Account created, redirected to login | **PASS** |
| **TC-02** | Registration | Prevent duplicate username registration | Username: `testuser` (existing) | Display error alert: "Username or Email already registered" | Flash alert displayed correctly | **PASS** |
| **TC-03** | Login | Validate successful authentication | Username: `admin`, Pass: `Admin@123` | Logged in successfully, session established, redirect to dashboard | Dashboard loaded with admin controls | **PASS** |
| **TC-04** | Login | Reject invalid password | Username: `admin`, Pass: `WrongPass` | Display error alert: "Invalid credentials" | Invalid credentials error shown | **PASS** |
| **TC-05** | Article Detection | Classify obvious sensational Fake News article text | Text: "SHOCKING EXPOSED: Secret Underground Bunker Discovered Containing World Leader Cloning Lab!" | Model predicts **Fake News** with >90% confidence | Predicted **Fake News** (99.4% confidence) | **PASS** |
| **TC-06** | Article Detection | Classify authentic Reuters/AP news article text | Text: "WASHINGTON (Reuters) - The U.S. Senate passed a comprehensive $1.2 trillion infrastructure package today..." | Model predicts **Real News** with >90% confidence | Predicted **Real News** (98.8% confidence) | **PASS** |
| **TC-07** | File Upload | Classify news via `.txt` file upload | Upload valid `.txt` file containing news body | Text loaded into form and classified successfully | File loaded, classification executed | **PASS** |
| **TC-08** | File Upload | Reject non-txt file extension | Upload `.pdf` or `.docx` file | Alert: "Please select a valid .txt file" | File rejected, notification shown | **PASS** |
| **TC-09** | Prediction History | Verify search filtering in history table | Search query `Infrastructure` | Table filters to display matching article records only | Table filtered accurately | **PASS** |
| **TC-10** | Prediction History | Delete single prediction log | Click trash icon on record #1 | Record removed from SQLite database and table UI refreshed | Record deleted, success toast shown | **PASS** |
| **TC-11** | Admin Control | Toggle user role from User to Admin | Click "Toggle Role" for `demouser` | User role updated to `admin` in database | Role updated to `admin` | **PASS** |
| **TC-12** | Admin Control | Prevent admin self-deletion | Click "Delete User" on current admin account | Error message: "You cannot delete your own admin account" | Action blocked, warning shown | **PASS** |

---

## 🔒 2. Security Test Suite

| Test Case ID | Vulnerability Test | Procedure / Payload | Expected Security Behavior | Status |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | SQL Injection | Input `' OR '1'='1` into login form | Parameterized SQLite queries neutralize payload; authentication fails | **PASS** |
| **SEC-02** | Cross-Site Scripting (XSS) | Input `<script>alert('XSS')</script>` in article title | Jinja2 escaping converts HTML tags to safe string entities | **PASS** |
| **SEC-03** | Unauthorized Route Access | Attempt direct navigation to `/admin` while unauthenticated | Intercepted by `@admin_required`, redirected to login page | **PASS** |
| **SEC-04** | Session Tampering | Modify session cookie data manually | Server signature verification invalidates modified session | **PASS** |

---

## 📈 3. Machine Learning Model Benchmark Matrix

| Algorithm | Training Samples | Test Accuracy | Precision | Recall | F1 Score | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Logistic Regression** | 960 | **98.33%** | **98.40%** | **98.30%** | **98.35%** | **SELECTED (Active Engine)** |
| **Support Vector Machine (LinearSVC)** | 960 | **97.92%** | 97.80% | 98.00% | 97.90% | Benchmark Passed |
| **Random Forest Classifier** | 960 | **96.67%** | 96.50% | 96.80% | 96.65% | Benchmark Passed |
| **Multinomial Naive Bayes** | 960 | **95.83%** | 95.90% | 95.70% | 95.80% | Benchmark Passed |
