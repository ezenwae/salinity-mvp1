FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p app/data && python - <<'PY'
import sqlite3, pathlib
pathlib.Path('app/data').mkdir(parents=True, exist_ok=True)
con = sqlite3.connect('app/data/salinity.db')
con.executescript(open('scripts/schema.sql').read())
con.close()
PY
EXPOSE 8080
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8080"]
