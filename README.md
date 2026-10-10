# SmartGuard AI

Projet PIC 5A Big Data & IA consacré à la détection explicable d'anomalies sur une ligne d'embouteillage simulée.

Le dépôt contient :

- un générateur déterministe de mesures industrielles et d'anomalies ;
- deux modèles comparés : Isolation Forest et PCA temporelle ;
- un pipeline local démontrable de bout en bout ;
- un mode streaming Kafka/Redpanda et un stockage historisé ;
- une API FastAPI et un tableau de bord Streamlit ;
- des tests, un journal de validation et une configuration Docker Compose ;
- les rapports LaTeX/PDF et les présentations PowerPoint des quatre séances.

## Démonstration locale

```bash
python -m pip install -r requirements.txt
python scripts/run_local_demo.py --samples 6000
python -m pytest -q
```

Résultats générés :

- `data/generated/production.csv`
- `data/processed/predictions.csv`
- `data/processed/alerts.jsonl`
- `data/processed/smartguard.db`
- `artifacts/metrics.json`
- `artifacts/model_bundle.joblib`

## Services applicatifs

```bash
uvicorn smartguard.api:app --host 0.0.0.0 --port 8000
streamlit run src/smartguard/dashboard.py --server.port 8501
```

## Démonstration conteneurisée

```bash
docker compose up --build
```

Le tableau de bord est exposé sur `http://localhost:8501`, l'API sur `http://localhost:8000` et la documentation OpenAPI sur `http://localhost:8000/docs`.

## Documents

Les sources LaTeX sont dans `docs/latex/`. Chaque document peut être compilé avec `latexmk -pdf -interaction=nonstopmode <fichier.tex>`. Les PDF prêts à remettre sont dans `output/pdf/` et les présentations dans `output/pptx/`.

Les informations d'équipe et d'encadrement se modifient une seule fois dans `docs/latex/project-meta.tex`.

