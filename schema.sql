-- 1. Main Shows Table (Atomic attributes only)
CREATE TABLE shows (
 show_id VARCHAR(20) PRIMARY KEY,
 type VARCHAR(20) NOT NULL,
 title VARCHAR(255) NOT NULL,
 release_year INT,
 rating VARCHAR(20),
 duration VARCHAR(50),
 description TEXT
);

-- 2. Genres Table (Normalized lookup table)
CREATE TABLE genres (
 genre_id SERIAL PRIMARY KEY,
 genre_name VARCHAR(100) UNIQUE NOT NULL
);

-- 3. Junction Table for Shows and Genres (Many-to-Many relationship)
CREATE TABLE show_genres (
 show_id VARCHAR(20) REFERENCES shows(show_id) ON DELETE CASCADE,
 genre_id INT REFERENCES genres(genre_id) ON DELETE CASCADE,
 PRIMARY KEY (show_id, genre_id)
);

-- 4. Users Table (For your recommendation system)
CREATE TABLE users (
 user_id SERIAL PRIMARY KEY,
 username VARCHAR(100) NOT NULL
);

-- 5. User Interactions Table (Behavioral data for KNN model)
CREATE TABLE user_interactions (
 interaction_id SERIAL PRIMARY KEY,
 user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
 show_id VARCHAR(20) REFERENCES shows(show_id) ON DELETE CASCADE,
 interaction_score FLOAT, -- e.g., view count, watch time, or rating
 timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- .6 Recommendation Table
CREATE TABLE IF NOT EXISTS recommendations(
 id SERIAL PRIMARY KEY,
 user_id INT,
 recommended_product_id VARCHAR(50),
 score FLOAT
);