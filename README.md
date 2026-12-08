# 🤖 Enterprise AI Customer Support Chatbot

An AI-powered customer support assistant built with **Flask** and the **Groq API (LLM)**.
It understands customer queries, generates helpful answers, remembers the conversation and
presents everything in a clean, professional chat interface.

> **Live Demo:** _add your Vercel link here_ · **Repository:** _add your GitHub link here_

## 📸 Screenshots
Add your screenshots to `docs/screenshots/` and reference them here:

![Chat UI](docs/screenshots/chat.png)

## 🎯 Business Problem
Companies receive thousands of customer queries every day. This chatbot answers common
questions automatically, reducing response time and support workload.

## ✨ Features
- **AI Chat System** – user sends a message, the LLM generates a helpful reply
- **Conversation Memory** – previous messages are sent with each request (last 20)
- **AI Persona** – professional enterprise support system prompt (see `app.py`)
- **Error Handling** – empty messages, API errors (auth / rate limit / network), missing API key
- **Secure API Management** – keys in `.env`, `.env` is git-ignored, `.env.example` provided
- Typing indicator, quick-reply chips, "New chat" button, responsive design

## 🧰 Tech Stack
| Layer | Technology |
|-------|------------|
| Backend | Python, Flask, Groq API, python-dotenv |
| Frontend | HTML, CSS, JavaScript |
| Hosting | Vercel |

## 📁 Project Structure
```
enterprise-ai-chatbot/
├── app.py
├── requirements.txt
├── .env.example
├── vercel.json
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## 🚀 Installation
1. Clone the repo
   ```bash
   git clone <your-repo-url>
   cd enterprise-ai-chatbot
   ```
2. (Recommended) create a virtual environment
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```
3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
4. Get a free API key at https://console.groq.com/keys, then
   ```bash
   cp .env.example .env          # Windows: copy .env.example .env
   ```
   and put your key in `.env`:
   ```
   GROQ_API_KEY=your_real_key
   ```
5. Run
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000

## ☁️ Deploy on Vercel
1. Push the project to GitHub (**never** commit `.env`).
2. Go to https://vercel.com → *Add New Project* → import the repo.
3. In *Settings → Environment Variables* add `GROQ_API_KEY`.
4. Deploy. Vercel uses `vercel.json` automatically.

## 🔌 API
`POST /api/chat`
```json
{ "message": "Where is my order?", "history": [{"role": "user", "content": "Hi"}] }
```
Response: `{ "reply": "..." }` or `{ "error": "..." }` with a proper HTTP status.

## 🔐 Security Notes
- API key is read only on the server from environment variables.
- `.env` is listed in `.gitignore`.
- User text is rendered with `textContent` (no HTML injection).

## 🔮 Future Improvements
Knowledge-base (RAG) answers, user login, ticket escalation, streaming responses.
