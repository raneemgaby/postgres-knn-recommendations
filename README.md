# Two-Way KNN Recommendation Pipeline (PostgreSQL + Docker + Flask)

A containerized recommendation pipeline that reads normalized relational data from PostgreSQL, computes item similarity with `scikit-learn` (`NearestNeighbors`), writes recommendations back to PostgreSQL, and serves them via a Flask + Flasgger REST API.

**Full Architecture & Walkthrough:** Read the Medium Article(https://medium.com/@raneemjibreel85/building-a-two-way-knn-recommendation-pipeline-with-postgresql-docker-and-flask-895d14171b31?postPublishedType=initial)

## Project Structure
- `schema.sql` — Normalized PostgreSQL schema (`products`, `credits`, `recommendations`)
- `importing DB into postgreSQL DB.py` — Data ingestion into PostgreSQL
- `adapting SQL query to python.py` — Feature extraction, KNN computation, and database write-back
- `api.py` — Flask + Flasgger REST API with Swagger UI
- `docker-compose.yml` — Multi-container setup with persistent PostgreSQL volume

## Quick Start
1. Start the containers:
   ```bash
   docker compose up -d --build

2. Run the ingestion and KNN recommendation scripts:
   ```bash
   python "importing DB into postgreSQL DB.py"
   python "adapting SQL query to python.py"

3. Launch the API and open Swagger UI at http://localhost:5000/apidocs:
   ```bash
   python api.py
