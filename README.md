# 🎬 CineAI – Movie Recommendation System

A content-based movie recommendation system that recommends similar movies based on movie metadata such as genres, keywords, cast, and director.

The project uses Machine Learning techniques to calculate similarity between movies and provides an interactive Streamlit web application for users to search for a movie and discover similar films.

---

## 🚀 Features

- 🎬 Content-based movie recommendations
- 🔎 Movie title search
- ✨ Fuzzy matching for misspelled or partially entered titles
- 🎯 Configurable number of recommendations
- 🎲 "Surprise Me" movie recommendation
- 🕒 Recent search history
- ❤️ Personal watchlist
- 📊 Similarity score for recommended movies
- 💻 Interactive Streamlit web interface
- ⚡ Cached model/data loading for faster application performance

---

## 🧠 How It Works

The recommendation system follows a content-based filtering approach.

### 1. Data Processing

Movie metadata such as:

- Genres
- Keywords
- Cast
- Director

is combined into a single feature representation for each movie.

### 2. Feature Extraction

Scikit-learn's `CountVectorizer` converts the combined movie metadata into numerical vectors.

### 3. Similarity Calculation

Cosine similarity is used to measure how similar the feature vectors of two movies are.

Movies with higher cosine similarity are considered more similar.

### 4. Recommendation

When a user selects a movie, the system:

1. Finds the selected movie in the dataset.
2. Retrieves its similarity scores.
3. Sorts movies based on similarity.
4. Returns the top-N most similar movies.

---

## 🛠️ Tech Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- CountVectorizer
- Cosine Similarity
- Streamlit
- Pickle

---

## 📂 Project Structure

```text
Movie_recommender_system/
│
├── mrsapp.py
├── recommender.ipynb
├── model/
│   ├── movies.pkl
│   └── similarity.pkl
├── requirements.txt
└── README.md