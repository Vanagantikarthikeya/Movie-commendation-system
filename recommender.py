import os
import pandas as pd
from models import db, Rating, Movie

try:
    import google.generativeai as genai
    GENAI_INSTALLED = True
except ImportError:
    GENAI_INSTALLED = False

explanation_cache = {}

def generate_explanation(user, movie, is_cold_start):
    cache_key = (user.id, movie.id)
    if cache_key in explanation_cache:
        return explanation_cache[cache_key]

    default_text = "Recommended based on your preferences and ratings."
    
    if not GENAI_INSTALLED:
        return default_text

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return default_text
        
    likes = user.favorite_genres if user.favorite_genres else "General movies"
    prompt = (f"User likes: {likes}. "
              f"Movie genre: {movie.genre}. "
              "Explain in 1 short sentence why this movie is recommended.")
              
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        text = response.text.replace('\n', ' ').strip()
        explanation_cache[cache_key] = text
        return text
    except Exception:
        return default_text

try:
    from surprise import Dataset, Reader, SVD
    SURPRISE_INSTALLED = True
except ImportError:
    SURPRISE_INSTALLED = False

def get_top_n_recommendations(user_id, n=5):
    from models import User
    user = User.query.get(user_id)
    user_ratings = Rating.query.filter_by(user_id=user_id).all()
    
    # Cold start check
    if len(user_ratings) == 0 and user and user.favorite_genres:
        fav_genres = [g.strip() for g in user.favorite_genres.split(',')]
        matched_movies = Movie.query.filter(Movie.genre.in_(fav_genres)).limit(n).all()
        if matched_movies:
            return matched_movies, True

    all_ratings = Rating.query.all()
    if len(all_ratings) < 5:
        return [], False

    if not SURPRISE_INSTALLED:
        # Fallback mocked logic so the application does not crash due to the Library Installation error!
        all_movies = Movie.query.all()
        rated_movie_ids = [r.movie_id for r in user_ratings]
        
        unrated_movies = [m for m in all_movies if m.id not in rated_movie_ids]
        return unrated_movies[:n], False
        
    # Standard logic
    data = []
    for r in all_ratings:
        data.append({
            'user_id': r.user_id,
            'movie_id': r.movie_id,
            'rating': r.rating
        })
    df = pd.DataFrame(data)
    
    reader = Reader(rating_scale=(1, 5))
    dataset = Dataset.load_from_df(df[['user_id', 'movie_id', 'rating']], reader)
    
    trainset = dataset.build_full_trainset()
    algo = SVD()
    algo.fit(trainset)
    
    all_movies = Movie.query.all()
    all_movie_ids = [m.id for m in all_movies]
    
    user_ratings = Rating.query.filter_by(user_id=user_id).all()
    rated_movie_ids = [r.movie_id for r in user_ratings]
    
    unrated_movie_ids = [m_id for m_id in all_movie_ids if m_id not in rated_movie_ids]
    if not unrated_movie_ids:
        return [], False
        
    predictions = []
    for m_id in unrated_movie_ids:
        pred = algo.predict(user_id, m_id).est
        predictions.append((m_id, pred))
        
    predictions.sort(key=lambda x: x[1], reverse=True)
    
    top_movie_ids = [m_id for m_id, _ in predictions[:n]]
    
    top_movies_objects = Movie.query.filter(Movie.id.in_(top_movie_ids)).all()
    
    ordered_movies = []
    for m_id in top_movie_ids:
        for movie in top_movies_objects:
            if movie.id == m_id:
                ordered_movies.append(movie)
                break
                
    return ordered_movies, False

def get_similar_user_recommendations(user_id, n=6):
    from models import Rating, Movie
    from collections import Counter
    
    # 1. Get current user's highly rated movies (e.g. >= 4)
    user_ratings = Rating.query.filter(Rating.user_id == user_id, Rating.rating >= 4).all()
    liked_movie_ids = [r.movie_id for r in user_ratings]
    
    # All movies already rated by the user
    all_user_ratings = Rating.query.filter_by(user_id=user_id).all()
    user_rated_ids = [r.movie_id for r in all_user_ratings]
    
    recommended_movies = []
    
    if liked_movie_ids:
        # 2. Find other users who also liked these movies
        similar_ratings = Rating.query.filter(
            Rating.movie_id.in_(liked_movie_ids),
            Rating.user_id != user_id,
            Rating.rating >= 4
        ).all()
        
        similar_user_ids = [r.user_id for r in similar_ratings]
        
        if similar_user_ids:
            # 3. Find movies highly rated by these similar users, not rated by current user
            potential_recs = Rating.query.filter(
                Rating.user_id.in_(similar_user_ids),
                Rating.rating >= 4,
                ~Rating.movie_id.in_(user_rated_ids)
            ).all()
            
            # 4. Count frequencies
            movie_frequencies = Counter([r.movie_id for r in potential_recs])
            top_movie_ids = [m_id for m_id, count in movie_frequencies.most_common(n)]
            
            if top_movie_ids:
                recommended_movies = Movie.query.filter(Movie.id.in_(top_movie_ids)).all()
    
    # Fallback: if not enough similar users or recommendations, show popular unrated movies
    if not recommended_movies:
        all_ratings = Rating.query.filter(~Rating.movie_id.in_(user_rated_ids), Rating.rating >= 4).all()
        movie_frequencies = Counter([r.movie_id for r in all_ratings])
        top_movie_ids = [m_id for m_id, count in movie_frequencies.most_common(n)]
        
        if top_movie_ids:
            recommended_movies = Movie.query.filter(Movie.id.in_(top_movie_ids)).all()
        else:
            # Absolute fallback: random movies
            import random
            all_unrated = Movie.query.filter(~Movie.id.in_(user_rated_ids)).all()
            recommended_movies = random.sample(all_unrated, min(n, len(all_unrated)))
            
    return recommended_movies

personality_cache = {}

def generate_personality_insight(user, dominant_genres):
    if not dominant_genres:
        return "Start rating movies to discover your unique movie personality!"
        
    genres_str = " and ".join(dominant_genres)
    cache_key = f"personality_{user.id}_{genres_str}"
    
    if cache_key in personality_cache:
        return personality_cache[cache_key]
        
    default_text = f"You seem to be a fan of {genres_str} movies, showing a taste for engaging storytelling!"
    
    if not GENAI_INSTALLED:
        return default_text
        
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return default_text
        
    prompt = f"User likes {genres_str} movies. Generate a fun, engaging, and short movie personality insight in exactly one sentence."
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        text = response.text.replace('\n', ' ').strip()
        personality_cache[cache_key] = text
        return text
    except Exception:
        return default_text
