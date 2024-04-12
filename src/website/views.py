# store the standard routes for the website 
from flask import Blueprint, render_template, request
from . import db
# Blueprint is a way to seperate the app out for all of the views into different files
from flask_login import login_required, current_user
from .models import Recommendation, WatchedMovie
from .functions import QuizFunctions, MovieCards

#set up a blueprint for the flask application
views = Blueprint('views', __name__) 

# create a route 
@views.route('/')
@views.route('/home')
@login_required
#Changed this ****
def home():
    user_id = current_user.id
    # Query for distinct movie_ids to avoid duplicates and limit the number of recommendations to 10
    recommendations = (Recommendation.query
                       .filter_by(user_id=user_id)
                       .distinct(Recommendation.movie_id)
                       .limit(10)
                       .all())
    
    return render_template("home.html", user=current_user, recommendations=recommendations)

@views.route('/profile', methods=['GET', 'POST'])
@login_required	
def profile():

    user_id = current_user.id
    # this returns a list of all recommendations
    recommendations = Recommendation.query.filter_by(user_id=user_id).all()
    # this returns a list of all watched movies
    watched_movies = WatchedMovie.query.filter_by(user_id=user_id).all()
    
    # MovieCard Function to print all of the movies
    # we will be storing the movies in a list of dictionaries
    if request.method == 'POST':
        selected_recommendations = request.form.getlist('recommendations')
        for recommendation_id in selected_recommendations:
            recommendation = Recommendation.query.get(recommendation_id)
            if recommendation:
                watched_movie = WatchedMovie(user_id=user_id, movie_id=recommendation.movie_id)
                db.session.add(watched_movie)

        db.session.commit()
        
    #Changed***
    return render_template('profile.html',recommendations=recommendations, watched_movies=watched_movies )
	
	
@views.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    user_id = current_user.id
    # this exists so that we can explain the difference between the types of quizzes
    if request.method == 'POST':
         pass
    
    return render_template('quiz.html', user=current_user)

@views.route('/quizsimilar', methods=['GET', 'POST'])
@login_required
def quiz_similar():
    user_id = current_user.id
    recommendations = Recommendation.query.filter_by(user_id=user_id).all()
    # Get the movie_id for recommendations and watched movies
    movie_ids = WatchedMovie.query.filter_by(user_id=user_id).with_entities(WatchedMovie.movie_id).all()
    movie_ids_list = [movie_id[0] for movie_id in movie_ids]
    QuizFunctions.generate_similar_quiz_results(movie_ids_list) 

    if request.method == 'POST':
         pass
    
    return render_template('quizsimilar.html', user=current_user)
 
@views.route('/newquiz', methods=['GET', 'POST'])
@login_required
def quiz_new():
    user_id = current_user.id
    if request.method == 'POST':
        pass

    return render_template('newquiz.html', user=current_user)
