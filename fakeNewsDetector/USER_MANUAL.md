# TruthGuard AI - User Manual & Operating Guide

Welcome to the **TruthGuard AI Fake News Detection Platform**. This manual provides detailed instructions for navigating the user interface and operating the AI classification features.

---

## 🚀 1. User Registration & Authentication

1. Navigate to `http://127.0.0.1:5000/login`.
2. To create a new account, click **Register here**, fill in your details (username, email, password), and submit.
3. Use your credentials to log in. Default credentials supplied:
   - **Administrator**: Username `admin` | Password `Admin@123`
   - **Standard User**: Username `demouser` | Password `Demo@123`

---

## 📊 2. Dashboard Navigation

Upon logging in, the **Analytics Dashboard** displays:
- **Total Predictions**: Total count of articles classified by your account (or system-wide if admin).
- **Fake vs. Real Counts**: Breakdown of detected misinformation versus verified news.
- **Prediction Timeline**: Chart showing daily analysis trends.
- **Classification Distribution**: Doughnut chart rendering the Fake/Real ratio.
- **Recent Activity Ticker**: Audit logs of actions taken.

---

## 🔍 3. Analyzing an Article (Fake News Detection)

1. Click **Detect News** on the left sidebar navigation.
2. Choose one of two input methods:
   - **Method A (Paste Text)**: Enter an optional title and paste the full body text into the text area.
   - **Method B (File Upload)**: Upload a `.txt` article for text classification, or a PNG/JPG/WEBP/GIF image or MP4/MOV/AVI/MKV/WEBM video for basic file inspection.
3. Click **Run Classification Engine**.
4. The system will display:
   - **Text result**: The model flags language patterns as potentially misleading or reports that no such pattern was flagged. It does not establish whether claims are true.
   - **Media result**: Always shown as **Authenticity Unverified**. The app checks basic file properties; it does not currently detect deepfakes or verify media provenance.
   - **Model score (%)**: A score from the text classifier, not a calibrated probability that the story is true. Check important claims against multiple reliable sources.
   - **Probability Breakdown**: Individual probability percentages for Fake and Real labels.
   - **Processing Speed**: Execution latency in seconds.

---

## 📜 4. Managing Prediction History

1. Click **Prediction History** on the sidebar.
2. Filter predictions by keyword search or category dropdown (Fake Only / Real Only).
3. Click the **Eye Icon** to open a detailed modal showing full text content and diagnostics.
4. Click the **Trash Icon** to delete a single prediction, or click **Clear All History** to wipe all records.

---

## 🛡️ 5. Admin Panel Operations (Admins Only)

- Access **Admin Panel** via the sidebar.
- **Manage Users**: View registered accounts, grant/revoke administrator rights with **Toggle Role**, or delete user accounts.
- **System Audit Trail**: Review security events, login attempts, and record deletions.
