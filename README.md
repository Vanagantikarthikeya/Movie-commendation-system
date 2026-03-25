# 🎬 AI-Powered Movie Recommendation System

*A smart, feature-rich, and transparent movie recommendation web application built with Python, Flask, and the Gemini API. Explore movies beyond your usual tastes and understand exactly why they were (or weren't) recommended to you!*

---

## 🚀 Features

### 📌 Core Functionality
- **Collaborative Filtering:** Delivers highly accurate movie suggestions using SVD (Singular Value Decomposition) machine learning algorithms.
- **Cold Start Handling:** Intelligently onboards new users by capturing favorite genres upfront to ensure day-one recommendations.
- **Watchlist System:** Save, track, and manage your favorite movies intuitively.

### 🤖 AI Integration
- **AI-Based Explanations:** Powered by the **Gemini API** to generate human-like reasoning explaining exactly *why* a movie suits your profile.
- **Personality Insight:** Synthesizes your watch history into a fun, single-sentence AI-generated personality description.

### 🎨 UX & Discovery
- **Natural Language Search:** Search natively using everyday language (e.g., *"Action movies with a good story"* or *"Movies like Interstellar"*).
- **Mood-Based Routing:** One-click filtering routing you straight to movies matching emotions like 😊 *Happy*, 😢 *Sad*, 🔥 *Action*, or 🧠 *Mind-bending*.
- **Quick Pick ("Surprise Me"):** Instantly rolls a top-rated unseen movie when you can't decide what to watch.

### 🔬 Transparency & Advanced Metrics
- **"Why NOT Recommended?":** A transparent lookup tool addressing the filter bubble—explaining exactly why the algorithm skipped a specific movie for your profile.
- **Discover New Genres:** Deliberately challenges your watch history by recommending top-tier movies completely outside of your dominant genres.
- **Similar Users (Social Filtering):** Maps your ratings against the community to find and recommend hidden gems loved by users with parallel tastes.

---

## 🛠️ Tech Stack

- **Backend:** Flask (Python)
- **Database:** SQLite & SQLAlchemy
- **Machine Learning:** scikit-surprise (SVD)
- **AI API:** Google Generative AI (Gemini)
- **Frontend:** HTML5, Vanilla CSS, Bootstrap 5, Jinja2 Templating

---

## 📸 Screenshots

> *(Placeholder: Add screenshots of your application here! Consider adding images of the Home Dashboard, AI Personality Insight card, and the "Why Not Recommended" explanation screen.)*
>
> `![Home Page](/docs/home.png)`  
> `![Recommendations](/docs/recommendations.png)`

---

## ⚙️ Installation & Setup

Follow these steps to run the application locally on your machine.

**1. Clone the repository**
```bash
git clone https://github.com/yourusername/movie-recommendation-system.git
cd movie-recommendation-system
```

**2. Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up environment variables**
Create a `.env` file in the root directory and add your Gemini API Key (see [Environment Variables](#-environment-variables) below).

**5. Run the application**
```bash
python app.py
```
*The app will be running at `http://127.0.0.1:5000/`*

---

## 🔑 Environment Variables

To utilize the AI explanation features, secure your Google Gemini API key inside a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

---

## ▶️ Usage

1. **Register/Login:** Create a new account. If you're a new user, you'll be prompted to select at least 3 favorite genres.
2. **Rate Movies:** Browse the catalog and submit out-of-5-star ratings to build your unique profile.
3. **Get Recommendations:** Click **Recommend** to see your top SVD-predicted movies along with custom AI-generated explanations.
4. **Explore:** 
   - Type conversational queries into the **Search** bar.
   - Hit **Surprise Me** for an instant random pick.
   - Click a **Mood** button to filter by your current emotional state.
   - Check out your **Personality** tab!

---

## 🧠 How It Works

* **Collaborative Filtering:** The system builds a matrix of all users and movie ratings, employing SVD to mathematically predict how highly you would rate unseen movies based on overlapping community trends.
* **Cold Start:** If you haven't rated any movies yet, the matrix falls back to a SQL query leveraging your hand-picked explicit genre preferences to ensure you never hit an empty screen.
* **AI Explanations:** The backend safely passes your dominant genre variables alongside a targeted movie genre to the Gemini API, fetching a lightweight 1-sentence analytical response.
* **Similar Users (Social):** Bypasses ML overhead by directly querying the database for other users who rated your favorite movies `> 4.0`, extracting *their* highly rated unseen movies.

---

## 🌟 Unique Features Highlight

* 🕵️ **Why NOT Recommended:** A completely unique transparency tool. Enter any movie into the lookup bar, and the system explicitly details whether you were locked out by a filter bubble, or if your predicted rating simply didn't make the Top-5 cut.
* 🚀 **Discover Feature:** Actively combats recommendation stagnation by explicitly excluding your top 2 dominant genres and forcing high-quality alternatives into your feed.
* 🎭 **Personality Insight:** Uses Gemini to synthesize your entire database footprint into a personalized, fun summary of your watch profile.

---

## 📌 Future Improvements

- [ ] Connect a live TMDB / IMDB API to pull real movie posters and dynamic cast metadata.
- [ ] Implement a completely generic "Forget History" reset button for users who want a fresh algorithm.
- [ ] Add a social "Friend" system where you can view other explicit users' watchlists.
- [ ] Incorporate hybrid Content-Based filtering analyzing movie descriptions and directors natively.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/yourusername/movie-recommendation-system/issues).

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 👤 Author

**Your Name**
* [LinkedIn](https://linkedin.com/in/yourusername)
* [GitHub](https://github.com/yourusername)
* [Portfolio](https://yourportfolio.com)
