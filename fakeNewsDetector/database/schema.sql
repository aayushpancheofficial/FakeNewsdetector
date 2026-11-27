-- AI-Powered Fake News Detection System Schema

DROP TABLE IF EXISTS activity_logs;
DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS model_experiments;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    article_title TEXT,
    article_text TEXT NOT NULL,
    prediction TEXT NOT NULL,
    confidence REAL NOT NULL,
    prob_fake REAL NOT NULL,
    prob_real REAL NOT NULL,
    processing_time REAL NOT NULL,
    input_type TEXT NOT NULL DEFAULT 'paste',
    filename TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE model_experiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    algorithm TEXT NOT NULL,
    accuracy REAL NOT NULL,
    precision_score REAL NOT NULL,
    recall_score REAL NOT NULL,
    f1_score REAL NOT NULL,
    cm_tn INTEGER NOT NULL DEFAULT 0,
    cm_fp INTEGER NOT NULL DEFAULT 0,
    cm_fn INTEGER NOT NULL DEFAULT 0,
    cm_tp INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER DEFAULT 0,
    trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    action TEXT NOT NULL,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
