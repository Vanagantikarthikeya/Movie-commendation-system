import os
import random
from collections import Counter
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Movie, Rating, Watchlist
from recommender import get_top_n_recommendations, generate_explanation

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movies.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

with app.app_context():
    db.create_all()
    try:
        from sqlalchemy import text
        db.session.execute(text('ALTER TABLE user ADD COLUMN favorite_genres VARCHAR(200)'))
        db.session.commit()
    except Exception:
        db.session.rollback()

    sample_movies_data = [
        {'title': 'Interstellar', 'genre': 'Sci-Fi'},
        {'title': 'Titanic', 'genre': 'Romance'},
        {'title': 'Inception', 'genre': 'Sci-Fi'},
        {'title': 'The Dark Knight', 'genre': 'Action'},
        {'title': 'The Matrix', 'genre': 'Sci-Fi'},
        {'title': 'Avengers: Endgame', 'genre': 'Action'},
        {'title': 'Pulp Fiction', 'genre': 'Crime'},
        {'title': 'Forrest Gump', 'genre': 'Drama'},
        {'title': 'The Shawshank Redemption', 'genre': 'Drama'},
        {'title': 'The Godfather', 'genre': 'Crime'},
        {'title': 'Jurassic Park', 'genre': 'Sci-Fi'},
        {'title': 'Star Wars: A New Hope', 'genre': 'Sci-Fi'},
        {'title': 'The Lord of the Rings: The Fellowship of the Ring', 'genre': 'Fantasy'},
        {'title': 'Fight Club', 'genre': 'Drama'},
        {'title': 'Goodfellas', 'genre': 'Crime'},
        {'title': 'The Silence of the Lambs', 'genre': 'Thriller'},
        {'title': 'Se7en', 'genre': 'Thriller'},
        {'title': 'Gladiator', 'genre': 'Action'},
        {'title': 'The Lion King', 'genre': 'Animation'},
        {'title': 'Toy Story', 'genre': 'Animation'},
        {'title': 'Finding Nemo', 'genre': 'Animation'},
        {'title': 'Up', 'genre': 'Animation'},
        {'title': 'Wall-E', 'genre': 'Animation'},
        {'title': 'Spirited Away', 'genre': 'Animation'},
        {'title': 'The Terminator', 'genre': 'Action'},
        {'title': 'Terminator 2: Judgment Day', 'genre': 'Action'},
        {'title': 'Die Hard', 'genre': 'Action'},
        {'title': 'Mad Max: Fury Road', 'genre': 'Action'},
        {'title': 'Indiana Jones: Raiders of the Lost Ark', 'genre': 'Action'},
        {'title': 'E.T. the Extra-Terrestrial', 'genre': 'Sci-Fi'},
        {'title': 'Back to the Future', 'genre': 'Sci-Fi'},
        {'title': 'Alien', 'genre': 'Sci-Fi'},
        {'title': 'Blade Runner 2049', 'genre': 'Sci-Fi'},
        {'title': 'Arrival', 'genre': 'Sci-Fi'},
        {'title': 'The Martian', 'genre': 'Sci-Fi'},
        {'title': 'Avatar', 'genre': 'Sci-Fi'},
        {'title': 'The Notebook', 'genre': 'Romance'},
        {'title': 'Pride and Prejudice', 'genre': 'Romance'},
        {'title': 'La La Land', 'genre': 'Romance'},
        {'title': 'A Star is Born', 'genre': 'Romance'},
        {'title': 'Casablanca', 'genre': 'Romance'},
        {'title': 'The Hangover', 'genre': 'Comedy'},
        {'title': 'Superbad', 'genre': 'Comedy'},
        {'title': 'Step Brothers', 'genre': 'Comedy'},
        {'title': 'Dumb and Dumber', 'genre': 'Comedy'},
        {'title': 'Ghostbusters', 'genre': 'Comedy'},
        {'title': 'Groundhog Day', 'genre': 'Comedy'},
        {'title': 'The Truman Show', 'genre': 'Drama'},
        {'title': 'Schindler\'s List', 'genre': 'Drama'},
        {'title': 'A Beautiful Mind', 'genre': 'Drama'},
        {'title': 'The Pursuit of Happyness', 'genre': 'Drama'},
        {'title': 'Parasite', 'genre': 'Thriller'},
        {'title': 'Joker', 'genre': 'Drama'},
        {'title': 'Get Out', 'genre': 'Horror'},
        {'title': 'The Shining', 'genre': 'Horror'},
        {'title': 'A Nightmare on Elm Street', 'genre': 'Horror'},
        {'title': 'Halloween', 'genre': 'Horror'},
        {'title': 'It', 'genre': 'Horror'},
        {'title': 'Gone Girl', 'genre': 'Thriller'},
        {'title': 'Prisoners', 'genre': 'Thriller'}
    ]
    
    existing_movies = {m.title for m in Movie.query.all()}
    movies_to_add = [
        Movie(title=data['title'], genre=data['genre'])
        for data in sample_movies_data
        if data['title'] not in existing_movies
    ]
    if movies_to_add:
        db.session.add_all(movies_to_add)
        db.session.commit()

@app.context_processor
def inject_watchlist():
    if current_user.is_authenticated:
        saved_items = Watchlist.query.filter_by(user_id=current_user.id).all()
        return dict(user_watchlist_ids=[w.movie_id for w in saved_items])
    return dict(user_watchlist_ids=[])

@app.route("/")
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            return "Username already exists. <a href='/register'>Try again</a>"
            
        hashed_password = generate_password_hash(password) # default uses pbkdf2:sha256
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('select_preferences'))
        
    return render_template('register.html')

@app.route('/select_preferences', methods=['GET', 'POST'])
@login_required
def select_preferences():
    genres = ['Action', 'Comedy', 'Romance', 'Sci-Fi', 'Drama']
    if request.method == 'POST':
        selected_genres = request.form.getlist('genres')
        if len(selected_genres) < 3:
            return render_template('select_preferences.html', error="Please select at least 3 genres.", genres=genres)
        
        current_user.favorite_genres = ','.join(selected_genres)
        db.session.commit()
        return redirect(url_for('home'))
        
    return render_template('select_preferences.html', genres=genres)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('home'))
        else:
            return "Invalid username or password. <a href='/login'>Try again</a>"
            
    return render_template('login.html')

@app.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    query = request.form.get('query', '').strip() if request.method == 'POST' else request.args.get('query', '').strip()
    
    if not query:
        return render_template('search.html', movies=[], query="", reason="Please enter a search query.")
        
    query_lower = query.lower()
    all_movies = Movie.query.all()
    
    matched_genre = None
    reason = None
    
    # 1. Check for movie reference
    for movie in all_movies:
        if movie.title.lower() in query_lower:
            matched_genre = movie.genre
            reason = f"Movies similar to '{movie.title}' ({movie.genre})"
            break
            
    # 2. Check for mood keywords
    if not matched_genre:
        mood_mapping = {
            'happy': 'Comedy',
            'sad': 'Drama',
            'exciting': 'Action',
            'mind-blowing': 'Sci-Fi'
        }
        for mood, mapped_genre in mood_mapping.items():
            if mood in query_lower:
                matched_genre = mapped_genre
                reason = f"Matches your '{mood}' mood ({mapped_genre})"
                break
                
    # 3. Check for genre keywords
    if not matched_genre:
        genres = ['action', 'comedy', 'romance', 'sci-fi', 'drama', 'thriller']
        for g in genres:
            if g in query_lower:
                for movie in all_movies:
                    if movie.genre.lower() == g:
                        matched_genre = movie.genre
                        reason = f"Based on '{matched_genre}' genre"
                        break
                if matched_genre:
                    break

    if matched_genre:
        results = [m for m in all_movies if m.genre.lower() == matched_genre.lower()]
        return render_template('search.html', movies=results, query=query, reason=reason)
        
    return render_template('search.html', movies=[], query=query, reason="No results found. Try different keywords.")

@app.route('/mood/<mood_name>')
@login_required
def mood(mood_name):
    mood_mapping = {
        'happy': ('Comedy', '😊'),
        'sad': ('Drama', '😢'),
        'action': ('Action', '🔥'),
        'mind-bending': ('Sci-Fi', '🧠')
    }
    
    mood_key = mood_name.lower()
    if mood_key not in mood_mapping:
        return redirect(url_for('home'))
        
    mapped_genre, emoji = mood_mapping[mood_key]
    movies = Movie.query.filter(Movie.genre.ilike(mapped_genre)).all()
    
    return render_template('mood.html', movies=movies, mood=mood_name.capitalize(), emoji=emoji)

@app.route('/movies', methods=['GET', 'POST'])
@login_required
def movies():
    if request.method == 'POST':
        movie_id = request.form.get('movie_id')
        rating_value = request.form.get('rating')
        if movie_id and rating_value:
            existing_rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie_id).first()
            if existing_rating:
                existing_rating.rating = int(rating_value)
            else:
                new_rating = Rating(user_id=current_user.id, movie_id=movie_id, rating=int(rating_value))
                db.session.add(new_rating)
            db.session.commit()
        return redirect(url_for('movies'))
    
    all_movies = Movie.query.all()
    user_ratings = {r.movie_id: r.rating for r in Rating.query.filter_by(user_id=current_user.id).all()}
    return render_template('movies.html', movies=all_movies, user_ratings=user_ratings)

@app.route('/recommend')
@login_required
def recommend():
    recommendations, is_cold_start = get_top_n_recommendations(current_user.id, n=5)
    
    explanations = {}
    for i, movie in enumerate(recommendations):
        if i < 3:
            explanations[movie.id] = generate_explanation(current_user, movie, is_cold_start)
        else:
            explanations[movie.id] = "Recommended based on your preferences and ratings."
            
    return render_template('recommendations.html', movies=recommendations, is_cold_start=is_cold_start, explanations=explanations)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/watchlist')
@login_required
def watchlist():
    user_watchlist = Watchlist.query.filter_by(user_id=current_user.id).all()
    movie_ids = [w.movie_id for w in user_watchlist]
    movies = Movie.query.filter(Movie.id.in_(movie_ids)).all() if movie_ids else []
    return render_template('watchlist.html', movies=movies)

@app.route('/watchlist/add', methods=['POST'])
@login_required
def add_to_watchlist():
    movie_id = request.form.get('movie_id')
    next_url = request.form.get('next', url_for('movies'))
    
    if movie_id:
        existing = Watchlist.query.filter_by(user_id=current_user.id, movie_id=movie_id).first()
        if not existing:
            new_entry = Watchlist(user_id=current_user.id, movie_id=movie_id)
            db.session.add(new_entry)
            db.session.commit()
            flash('Added to watchlist!', 'success')
            
    return redirect(next_url)

@app.route('/watchlist/remove', methods=['POST'])
@login_required
def remove_from_watchlist():
    movie_id = request.form.get('movie_id')
    if movie_id:
        entry = Watchlist.query.filter_by(user_id=current_user.id, movie_id=movie_id).first()
        if entry:
            db.session.delete(entry)
            db.session.commit()
            flash('Removed from watchlist.', 'info')
            
    return redirect(url_for('watchlist'))

@app.route('/discover')
@login_required
def discover():
    user_ratings = Rating.query.filter_by(user_id=current_user.id).all()
    dominant_genres = []
    
    if user_ratings:
        fav_movie_ids = [r.movie_id for r in user_ratings if r.rating >= 3]
        if fav_movie_ids:
            fav_movies = Movie.query.filter(Movie.id.in_(fav_movie_ids)).all()
            genres = [m.genre for m in fav_movies]
            if genres:
                dominant_genres = [g[0] for g in Counter(genres).most_common(2)]
                
    if not dominant_genres and current_user.favorite_genres:
        dominant_genres = [g.strip() for g in current_user.favorite_genres.split(',')]
        
    all_movies = Movie.query.all()
    if dominant_genres:
        other_movies = [m for m in all_movies if m.genre not in dominant_genres]
        if len(other_movies) >= 6:
            results = random.sample(other_movies, 6)
        else:
            results = other_movies
            if not results:
                results = random.sample(all_movies, min(6, len(all_movies)))
    else:
        results = random.sample(all_movies, min(6, len(all_movies)))
        
    return render_template('discover.html', movies=results)

@app.route('/why_not', methods=['GET', 'POST'])
@login_required
def why_not():
    explanation = None
    searched_movie = None
    query = request.form.get('query', '').strip() if request.method == 'POST' else ''
    
    if query:
        movie = Movie.query.filter(Movie.title.ilike(f"%{query}%")).first()
        if not movie:
            explanation = "Sorry, we couldn't find a movie matching that name in our database."
            return render_template('why_not.html', explanation=explanation, query=query)
            
        searched_movie = movie
        rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
        if rating:
            explanation = f"You have already rated '{movie.title}' ({rating.rating}/5 stars). Recommendations only include unrated movies!"
            return render_template('why_not.html', explanation=explanation, query=query, movie=searched_movie)
            
        user_ratings = Rating.query.filter_by(user_id=current_user.id).all()
        dominant_genres = []
        
        if user_ratings:
            fav_movie_ids = [r.movie_id for r in user_ratings if r.rating >= 3]
            if fav_movie_ids:
                fav_movies = Movie.query.filter(Movie.id.in_(fav_movie_ids)).all()
                genres = [m.genre for m in fav_movies]
                if genres:
                    from collections import Counter
                    dominant_genres = [g[0] for g in Counter(genres).most_common(2)]
                    
        if not dominant_genres and current_user.favorite_genres:
            dominant_genres = [g.strip() for g in current_user.favorite_genres.split(',')]
            
        if not dominant_genres:
            explanation = "We don't have enough data about your preferences yet. Try rating more movies!"
        elif movie.genre not in dominant_genres:
            genres_str = " and ".join(dominant_genres)
            explanation = f"You usually prefer {genres_str} movies, but '{movie.title}' is a {movie.genre} movie."
        else:
            explanation = f"While '{movie.title}' matches your preferred genre ({movie.genre}), it currently has a lower predicted rating compared to your top recommendations."
            
    return render_template('why_not.html', explanation=explanation, query=query, movie=searched_movie)

@app.route('/similar-users')
@login_required
def similar_users():
    from recommender import get_similar_user_recommendations
    movies = get_similar_user_recommendations(current_user.id)
    return render_template('similar_users.html', movies=movies)

@app.route('/personality')
@login_required
def personality():
    user_ratings = Rating.query.filter_by(user_id=current_user.id).all()
    dominant_genres = []
    
    if user_ratings:
        fav_movie_ids = [r.movie_id for r in user_ratings if r.rating >= 3]
        if fav_movie_ids:
            fav_movies = Movie.query.filter(Movie.id.in_(fav_movie_ids)).all()
            genres = [m.genre for m in fav_movies]
            if genres:
                dominant_genres = [g[0] for g in Counter(genres).most_common(2)]
                
    if not dominant_genres and current_user.favorite_genres:
        dominant_genres = [g.strip() for g in current_user.favorite_genres.split(',')]
        
    from recommender import generate_personality_insight
    insight = generate_personality_insight(current_user, dominant_genres)
    
    return render_template('personality.html', insight=insight, genres=dominant_genres)

@app.route('/surprise')
@login_required
def surprise():
    user_ratings = Rating.query.filter_by(user_id=current_user.id).all()
    user_rated_ids = [r.movie_id for r in user_ratings]
    
    all_ratings = Rating.query.filter(~Rating.movie_id.in_(user_rated_ids), Rating.rating >= 4).all()
    if all_ratings:
        high_rated_movie_ids = list(set([r.movie_id for r in all_ratings]))
        potential_movies = Movie.query.filter(Movie.id.in_(high_rated_movie_ids)).all()
    else:
        potential_movies = Movie.query.filter(~Movie.id.in_(user_rated_ids)).all()
        
    if not potential_movies:
        potential_movies = Movie.query.all()
        
    movie = random.choice(potential_movies) if potential_movies else None
    
    return render_template('surprise.html', movie=movie)

if __name__ == "__main__":
    app.run(debug=True)
