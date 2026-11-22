from flask import Flask, jsonify, request  #import flask=web framework to create the web server object=app and return the requests responses in a json format
from flasgger import Swagger
import pandas as pd
from sklearn.neighbors import NearestNeighbors
import sqlalchemy as db
from sqlalchemy import text
from sklearn.preprocessing import StandardScaler
import numpy as np
import os

app = Flask(__name__)

DATABASE_URL = os.getenv("postgresql+psycopg2://postgres:yourpassword@localhost:5432/postgres")
engine = db.create_engine(DATABASE_URL)

def ensure_recommendations_table():
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS recommendations (
                    id SERIAL PRIMARY KEY,
                    user_id INT,
                    recommended_product_id VARCHAR(50),
                    score FLOAT
                );
                """
            )
        )

def fetch_recommendations_for_user(user_id):   #looking out for user requests
    ensure_recommendations_table()
    select_query = text(
        """
        SELECT recommended_product_id, score
        FROM recommendations
        WHERE user_id = :uid
        ORDER BY id DESC
        """
    )
    with engine.connect() as connection:
        rows = connection.execute(select_query, {"uid": user_id}).fetchall()

    if not rows:
        return None

    return [
        {"item_id": row.recommended_product_id, "score": float(row.score)}
        for row in rows
    ]


def generate_and_save_recommendations(user_id):     #generating new responses
    ensure_recommendations_table()

    df = pd.read_sql("SELECT * FROM products", engine)
    ml_df = df.dropna(subset=["release_year","type","genres","imdb_score"]).reset_index(drop=True)
    if len(ml_df) < 2:
        return []

    n_neighbors = min(6, len(ml_df))
    numeric_cols= ml_df[["release_year","imdb_score"]].values

    scaled_numeric=StandardScaler().fit_transform(numeric_cols)
    cat_cols=pd.get_dummies(ml_df[["type","genres"]],dtype=float).values

    X=np.hstack([scaled_numeric,cat_cols])
    nbrs = NearestNeighbors(n_neighbors=n_neighbors, algorithm="ball_tree").fit(X)

    query_idx = (user_id - 1) % len(ml_df)
    distances, indices = nbrs.kneighbors(X[query_idx].reshape(1, -1))
    rec_indices = indices[0][1:]
    rec_distances = distances[0][1:]
    recommendations_df = ml_df.iloc[rec_indices]

    insert_query = text(
        """
        INSERT INTO recommendations (user_id, recommended_product_id, score)
        VALUES (:uid, :pid, :score)
        """
    )

    saved_items = []
    with engine.begin() as connection:
        for i, (_, row) in enumerate(recommendations_df.iterrows()):
            item_id = str(row["id"])
            score = round(float(rec_distances[i]),4)
            connection.execute(
                insert_query,
                {"uid": user_id, "pid": item_id, "score": score},
            )
            saved_items.append({"item_id": item_id, "score": score})

    return saved_items


@app.route("/health", methods=["GET"])
def health_check():
    """Check if the API server is running."""
    return jsonify({"status": "ok"}), 200


@app.route("/recommendations/<int:user_id>", methods=["GET"])    #taking the integer that comes after the URL to specify the user request and map it out to an appropriate response
def get_user_recommendations(user_id):
    """Fetch recommendations for a specific user."""
    results = fetch_recommendations_for_user(user_id)
    if results is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user_id": user_id, "recommendations": results}), 200

@app.route("/recommendations/run", methods=["POST"])
def run_recommendations():
    """Generate and save recommendations for a user."""
    data=request.get_json(silent=True)

    if not isinstance(data,dict) or "user_id" not in data:
     return jsonify({"error":"Invalid request"}),400

    user_id=data["user_id"]

    if isinstance(user_id,(bool,)) or not isinstance(user_id,int) or user_id <=0:
     return jsonify({"error":"Invalid request"}),400

    saved_items = generate_and_save_recommendations(user_id)
    return jsonify({
        "user_id": user_id,
        "saved_count": len(saved_items),
        "recommendations": saved_items,
    }), 201


swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Recommendations API",
        "description": "Flask API for fetching and generating recommendations",
        "version": "1.0.0",
    },
    "paths": {
        "/health": {
            "get": {
                "summary": "Health check",
                "responses": {"200": {"description": "Server is healthy"}},
            }
        },
        "/recommendations/{user_id}": {
            "get": {
                "summary": "Get recommendations for a user",
                "parameters": [
                    {
                        "name": "user_id",
                        "in": "path",
                        "type": "integer",
                        "required": True,
                    }
                ],
                "responses": {
                    "200": {"description": "Recommendations list"},
                    "404": {"description": "User not found"},
                },
            }
        },
        "/recommendations/run": {
            "post": {
                "summary": "Generate and save recommendations",
                "parameters": [
                    {
                        "name": "body",
                        "in": "body",
                        "required": True,
                        "schema": {
                            "type": "object",
                            "properties": {"user_id": {"type": "integer"}},
                            "example": {"user_id": 1},
                        },
                    }
                ],
                "responses": {
                    "201": {"description": "Generated and saved"},
                    "400": {"description": "Invalid request"},
                },
            }
        },
    },
}

swagger = Swagger(app, template=swagger_template)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True) #connecting the to the traditional default Flask port when running a local server