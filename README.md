# 🏦 SmartBank FAQ Chatbot

A semantic banking FAQ chatbot built with Flask, Sentence Transformers and Google Gemini.

---

## Features

- Semantic Search using Sentence Transformers
- Cosine Similarity
- FAQ Retrieval
- Gemini AI fallback
- Modern Web Interface
- Banking FAQ Knowledge Base

---

## Technologies

- Python 3.10
- Flask
- Sentence Transformers
- Scikit-Learn
- NumPy
- Google Gemini API
- HTML
- CSS
- JavaScript

---

## Project Structure

```text
SmartBank_FAQ_Chatbot/
│
├── app.py
├── chatbot.py
├── embedding_model.py
├── gemini_service.py
├── config.py
├── faq.json
├── requirements.txt
├── README.md
│
├── templates/
│
├── static/
│
└── screenshots/
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/your_username/SmartBank_FAQ_Chatbot.git
```

Go to project folder

```bash
cd SmartBank_FAQ_Chatbot
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```

---

## Architecture

User Question

↓

Sentence Transformer

↓

Embedding

↓

Cosine Similarity

↓

Top FAQ

↓

High Similarity ?

↓

FAQ Answer

↓

Otherwise

↓

Gemini AI

---

## Screenshots

### Home

![Home](screenshots/home.png)

### Chat

![Chat](screenshots/chat.png)

### Architecture

![Architecture](screenshots/architecture.png)

---

## Author

Atimad BEL CAID

Master in Artificial Intelligence

Morocco