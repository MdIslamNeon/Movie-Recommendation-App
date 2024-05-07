from flask import Blueprint, render_template, request, session, redirect, url_for
from . import db
from sqlalchemy import desc
from flask_login import login_required, current_user
from .models import Recommendation, WatchedMovie, User, Friend, Review, Movies #last 4 should be moved to functions along with code for feed too lazy built it here
from .functions import QuizFunctions, MovieCards, DBAdditions, GeneralFunctions

#set up a blueprint for the flask application
views = Blueprint('views', __name__) 

@views.route('/', methods=['GET', 'POST'])
@views.route('/home', methods=['GET', 'POST'])
@login_required
def home():
    if request.method == 'POST':
        if 'review' in request.form:
            review_text = request.form.get('review')
            movie_id = request.form.get('movie_id')
            if review_text:
                new_review = Review(user_id=current_user.id, movie_id=movie_id, review_text=review_text)
                db.session.add(new_review)
                db.session.commit()
        elif 'add_friend' in request.form:
            friend_id = request.form.get('add_friend')
            new_friend = Friend(user_id_1=current_user.id, user_id_2=friend_id)
            db.session.add(new_friend)
            db.session.commit()
        return redirect(url_for('views.home'))

    user_id = current_user.id
    watched_movies_query = WatchedMovie.query.filter_by(user_id=user_id).order_by(desc(WatchedMovie.timestamp))
    #last 4 should be moved to functions along with code for feed too lazy built it here -- this code is what should be pulled out
    movies_details = {}
    for watched_movie in watched_movies_query.all():
        movie_info = Movies.query.get(watched_movie.movie_id)
        reviews = Review.query.filter_by(movie_id=watched_movie.movie_id).order_by(desc(Review.timestamp)).all()
        review_details = []
        for review in reviews:
            reviewer = User.query.get(review.user_id)
            review_details.append({
                'text': review.review_text,
                'author': reviewer.username,
                'author_id': reviewer.id,
                'is_friend': reviewer.id == user_id or reviewer.id in [f.user_id_2 for f in Friend.query.filter_by(user_id_1=user_id).all()]
            })
        movies_details[movie_info.title] = {
            'id': movie_info.movie_id,
            'year': movie_info.year,
            'url': movie_info.url,
            'reviews': review_details,
            'can_review': True,
            'timestamp': watched_movie.timestamp
        }
        
    sorted_movies_details = dict(sorted(movies_details.items(), key=lambda item: item[1]['timestamp'], reverse=True))

    return render_template("home.html", user=user_id, movies_details=sorted_movies_details)


@views.route('/profile', methods=['GET', 'POST'])
@login_required	
def profile():
    user_id = current_user.id
    recommended_ids = [recommended.movie_id for recommended in Recommendation.query.filter_by(user_id=user_id).all()]
    watched_ids = [watched.movie_id for watched in WatchedMovie.query.filter_by(user_id=user_id).all()]
    if request.method == 'POST':
        watched_items = [int(request.form[key]) for key in request.form if key.startswith('w')]
        """for recommendation_id in selected_recommendations:
            recommendation = Recommendation.query.get(recommendation_id)
            if recommendation:
                watched_movie = WatchedMovie(user_id=user_id, movie_id=recommendation.movie_id)
                db.session.add(watched_movie)

        db.session.commit()"""
    displayed_recommendations = MovieCards.display_information(recommended_ids)
    displayed_watched = MovieCards.display_information(watched_ids)
    return render_template('profile.html', user = current_user, displayed_recommendations=displayed_recommendations, displayed_watched=displayed_watched )
	
	
@views.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    return render_template('quiz.html', user=current_user)

@views.route('/quizsimilar', methods=['GET', 'POST'])
@login_required
def quiz_similar():
    user_id = current_user.id

    if request.method == 'POST':
        thirtyr = session.get('thirtyr', [])
        tempr = session.get('tempr', [])
        watched_items = [int(request.form[key]) for key in request.form if key.startswith('w')]
        not_interested_items = [int(request.form[key]) for key in request.form if key.startswith('ni')]

        all_affected_items = watched_items + not_interested_items
        for movie_id in all_affected_items:
            if movie_id in watched_items:
                DBAdditions.add_watched(user_id, movie_id)
            elif movie_id in not_interested_items:
                DBAdditions.add_not_interested(user_id, movie_id)
                #remove from recommendations
            thirtyr.remove(movie_id)
            tempr.remove(movie_id)
        if not all_affected_items:
            old_recommendations = Recommendation.query.filter_by(user_id=user_id).all()
            for recommendation in old_recommendations:
                db.session.delete(recommendation)
            DBAdditions.add_recommended(user_id, tempr)
            return redirect(url_for('views.profile'))

        session['thirtyr'] = thirtyr 
        session['tempr'] = tempr
        #regenerate thirtyr and tempr when they are less than 10

    if 'runqs1' not in session:
        session['runqs1'] = True
        thirtyr = QuizFunctions.generate_similar_quiz_results(user_id)
        tempr = thirtyr[:10]
        session['thirtyr'] = thirtyr
        session['tempr'] = tempr

    displayed = MovieCards.display_information(session.get('tempr', []))
    return render_template('quizsimilar.html', user=current_user, displayed=displayed)
 
@views.route('/newquiz', methods=['GET', 'POST'])
@login_required
def quiz_new():
    user_id = current_user.id
    genre_list = ['Action', 'Adventure', 'Animation', 'Biography', 'Comedy', 'Crime', 'Documentary', 'Drama', 'Family',
                  'Fantasy', 'Film-Noir', 'History', 'Horror', 'Music', 'Musical', 'Mystery', 'Romance', 'Sci-Fi', 'Short',
                  'Sport', 'Thriller', 'War', 'Western']

    if request.method == 'POST':
        if 'selected_genres' not in session:
            genre_select = [request.form[key] for key in request.form if key.startswith('s')]
            session['selected_genres'] = genre_select
            return redirect(url_for('views.quiz_new'))
        if 'selected_actors' not in session:
            actor_select = [request.form[key] for key in request.form if key.startswith('a')]
            session['selected_actors'] = actor_select
            return redirect(url_for('views.quiz_new'))

        if 'selected_directors' not in session:
            director_select = [request.form[key] for key in request.form if key.startswith('d')]
            session['selected_directors'] = director_select
            return redirect(url_for('views.quiz_new'))

        if 'selected_languages' not in session:
            language_select = [request.form[key] for key in request.form if key.startswith('l')]
            session['selected_languages'] = language_select
            return redirect(url_for('views.quiz_new'))

        if 'selected_movies' not in session:
            movies_selected = [int(request.form[key]) for key in request.form if key.startswith('w')]
            #movies_selected_havent_watched = [int(request.form[key]) for key in request.form if key.startswith('dw')]
            for movie in movies_selected:
                DBAdditions.add_watched(user_id, movie)
            session['selected_movies'] = movies_selected
            return redirect(url_for('views.quiz_new'))

        if 'writer_info' not in session:
            movies_liked = [int(request.form[key]) for key in request.form if key.startswith('li')]
            movies_didnt_like = [int(request.form[key]) for key in request.form if key.startswith('dl')]
            for movie in movies_didnt_like:
                DBAdditions.add_not_interested(user_id, movie)
            session['writer_info'] = movies_liked
            return redirect(url_for('views.quiz_new'))

    if 'selected_genres' not in session:
        return render_template('newquiz.html', user=current_user, stage='genre_selection', genre_list=genre_list)

    if 'selected_actors' not in session:
        selected_genres = session.get('selected_genres', [])
        actor_list = QuizFunctions.selection(selected_genres, 1) if selected_genres else {}
        return render_template('newquiz.html', user=current_user, stage='actor_display', actor_list=actor_list)

    if 'selected_directors' not in session:
        selected_genres = session.get('selected_genres', [])
        director_list = QuizFunctions.selection(selected_genres, 2) if selected_genres else {}
        return render_template('newquiz.html', user=current_user, stage='director_display', director_list=director_list)

    if 'selected_languages' not in session:
        language_list = ['American Sign Language', 'Arabic', 'Bangla', 'Cantonese', 'Chaozhou', 'Chinese', 'Czech', 'Dinka', 
                         'Dutch', 'English', 'Finnish', 'French', 'German', 'Greek', 'Hebrew', 'Hindi', 'Indonesian', 'Irish', 
                         'Italian', 'Japanese', 'Korean', 'Latin', 'Mandarin', 'North American Indian', 'Nepali','Persian', 
                         'Portuguese', 'Russian', 'Spanish', 'Turkish']
        return render_template('newquiz.html', user=current_user, stage='language_display', language_list=language_list)
    
    if 'selected_movies' not in session:
        movie_list = QuizFunctions.generate_combinations(session['selected_genres'], session['selected_actors'], session['selected_directors'], [])
        displayed = MovieCards.display_information(movie_list[:20])
        session['movies_displayed'] = movie_list
        return render_template('newquiz.html', user=current_user, stage='movie_display', displayed=displayed)

    if 'writer_info' not in session:
        show_watched = session.get('selected_movies')
        new_displayed = MovieCards.display_information(show_watched)
        return render_template('newquiz.html', user=current_user, stage='movie_display2', displayed=new_displayed)

    writer_ids = session.get('writer_info')
    writers = QuizFunctions.get_writers(writer_ids)
    movie_list = QuizFunctions.generate_combinations(session['selected_genres'],  session['selected_actors'], session['selected_directors'], writers)
    new_list = GeneralFunctions.remove_watched_ids(movie_list, user_id)
    new_list = new_list[:10]
    old_recommendations = Recommendation.query.filter_by(user_id=user_id).all()
    for recommendation in old_recommendations:
        db.session.delete(recommendation)
    for t in new_list:
        new_recommendation = Recommendation(user_id=user_id, movie_id=t)
        db.session.add(new_recommendation)
    db.session.commit()
    session.pop('selected_genres', None)
    session.pop('selected_actors', None)
    session.pop('selected_directors', None)
    session.pop('selected_languages', None)
    session.pop('selected_movies', None)
    session.pop('writer_info', None)

    displayed = MovieCards.display_information(new_list)
    return render_template('newquiz.html', user=current_user, stage='movie_display3', displayed=displayed)



@views.route('/reset_quiz')
@login_required
def reset_quiz():
    session.pop('selected_genres', None)
    session.pop('selected_actors', None)
    session.pop('selected_directors', None)
    session.pop('selected_languages', None)
    session.pop('selected_movies', None)
    session.pop('writer_info', None)
    return redirect(url_for('views.quiz_new'))







