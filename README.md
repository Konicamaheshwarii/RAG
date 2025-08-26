# Dockerized RAG App (FastAPI + Angular)

This repo contains:
- **backend/** FastAPI RAG service (PDF upload + Q&A)
- **frontend/** Angular chat UI (uploads PDF and chats)
- **docker-compose.yml** for one-command run

## Quickstart

```bash
# In this folder:
docker-compose up --build
```

Open:
- Frontend: http://localhost:8080
- Backend API docs: http://localhost:8000/docs

### OpenAI (Optional)
If you want generative answers, pass your key:
```bash
OPENAI_API_KEY=sk-... docker-compose up --build
```
Otherwise, the app returns extractive answers (no external API).

### Development (without Docker)
- Backend:
  ```bash
  cd backend
  python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
  pip install -r requirements.txt
  uvicorn app.main:app --reload
  ```

- Frontend:
  ```bash
  cd frontend
  npm install
  npm start  # ng serve
  ```

Update `src/environments/environment.ts` to point to your backend URL in dev mode.
