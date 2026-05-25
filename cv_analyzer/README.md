# CV Analyzer AI

A Streamlit-based career advisory app that analyzes uploaded PDF resumes and provides personalized feedback using Gemini-compatible AI.

## Deployment Options

### 1. Run locally

1. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Start the app:
   ```bash
   streamlit run app.py
   ```
3. Open the browser at `http://localhost:8501`

### 2. Deploy with Docker

1. Build the image:
   ```bash
   docker build -t cv-analyzer-ai .
   ```
2. Run the container:
   ```bash
   docker run -p 8501:8501 cv-analyzer-ai
   ```
3. Open the browser at `http://localhost:8501`

### 3. Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Create a new app on Streamlit Cloud and point it to this repo.
3. Set the Streamlit entry point to `app.py`.
4. Add any required environment variables in the Streamlit dashboard if needed.

### 4. Deploy to Render

1. Push this repository to GitHub.
2. Create a new Web Service in Render and connect it to this repo.
3. Use `python` as the environment, or let Render use `render.yaml` if provided.
4. Set the start command to:
   ```bash
   streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```
5. Add `OPENAI_API_KEY` as a secret environment variable in Render.

### 5. Deploy to Heroku / Cloud Foundry

This repository includes a `Procfile` for platforms that honor it.

## Notes

- The app reads PDF resumes and uses the `openai` Python package configured for Gemini-compatible OpenAI endpoint.
- The `Dockerfile` and `.streamlit/config.toml` are included to make container deployment and Streamlit hosting easier.
- Keep your API key secret and do not store it in source control.
