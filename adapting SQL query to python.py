import sqlalchemy as db
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sqlalchemy import text
import os
# 1. Connecting to the database using engine
engine = os.getenv(db.create_engine(
    "postgresql+psycopg2://postgres:yourpassword@localhost:5432/postgres"
))

# 2. Write SQL query to fetch data from PostgreSQL
query = "SELECT * FROM products LIMIT 10;"

# 3. Execute the query and load it into a Pandas DataFrame
df = pd.read_sql(query, engine)
print("Data loaded successfully:")
print(df[["id", "title", "release_year"]].head())

# 4. Prepare features for KNN
ml_df = df.dropna(subset=["release_year"]).copy()
X = ml_df[["release_year"]].values

# 5. Fit the KNN Model
nbrs = NearestNeighbors(n_neighbors=4, algorithm="ball_tree").fit(X)

test_idx = 0
test_title = ml_df.iloc[test_idx]["title"]
test_product_id = ml_df.iloc[test_idx][
    "id"
]  # Using 'id' instead of 'show_id'

print(f"\n🎬 Finding recommendations for: {test_title}")

distances, indices = nbrs.kneighbors(X[test_idx].reshape(1, -1))
rec_indices = indices[0][1:]
recommendations = ml_df.iloc[rec_indices]

print("Recommended Shows:")
print(recommendations[["title", "release_year"]])

# 6. Two-Way Data Flow: Write/Store recommendations back into PostgreSQL
print("\nSaving recommendations back to PostgreSQL...")
with engine.begin() as connection:
    # Ensure the recommendations table exists
    connection.execute(
        text("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id SERIAL PRIMARY KEY,
            user_id INT,
            recommended_product_id VARCHAR(50),
            score FLOAT
        );
    """)
    )
    for _, row in recommendations.iterrows():
        insert_query = text("""
            INSERT INTO recommendations (user_id, recommended_product_id, score) 
            VALUES (:uid, :pid, :score)
        """)
        connection.execute(
            insert_query,
            {
                "uid": 1,
                "pid": row["id"],
                "score": float(distances[0][1]),
            },
        )
print("✅ Two-way data flow complete! Recommendations saved to database.")