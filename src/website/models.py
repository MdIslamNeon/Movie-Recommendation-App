# create database models
# the . means you can import from the current package
from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func
    
# EVERY TABLE NEEDS A PRIMARY KEY!!!!

# Define the User model to represent the users of the application
class User(db.Model, UserMixin):
    # Primary key: Unique identifier for each user
    id = db.Column(db.Integer, primary_key=True, unique=True, autoincrement=True)
    # Username of the user (must be unique)
    username = db.Column(db.String(25), unique=True)
    # Password of the user (cannot be null)
    password = db.Column(db.String(25), nullable=False)
    email = db.Column(db.String(25), unique=True)
    # Relationships to other models
    watched_movies = db.relationship('WatchedMovie')
    reviews = db.relationship('Review')
    recommendations = db.relationship('Recommendation', backref='user')
    friends = db.relationship('Friend', foreign_keys='Friend.user_id_1')
    
# Define the Movies model to represent individual movies in the database
class Movies(db.Model):
    movie_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50))
    url = db.Column(db.String(100), nullable=True)
    # Release year of the movie
    year = db.Column(db.Integer)
    # Relationships to associated models (genre, language, director, writer, actor)
    genres = db.relationship('Genre')
    languages = db.relationship('Language')
    directors = db.relationship('Director')
    writers = db.relationship('Writer')
    actors = db.relationship('Actor')

    # Constructor to initialize movie attributes
    def __init__(self, movie_id, title, url, year):
        self.movie_id = movie_id
        self.title = title
        self.url = url
        self.year = year
        

# a movie_id will have multiple relationships and one of them is a relationship with a table names genre
# which will have multiple genres.
class Genre(db.Model):
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
      # Genre name
    genre = db.Column(db.String(25))
    id = db.Column(db.Integer, primary_key=True)

    
# Constructor to initialize genre attributes
    def __init__(self, movie_id, genre):
        self.movie_id = movie_id
        self.genre = genre
# Define the Language model to represent different languages associated with a movie
class Language(db.Model):
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
    language = db.Column(db.String(25))
    id = db.Column(db.Integer, primary_key=True)

    def __init__(self, movie_id, language):
        self.movie_id = movie_id
        self.language = language
# Define the Director model to represent different directors associated with a movie
class Director(db.Model):
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
    director = db.Column(db.String(25))
    id = db.Column(db.Integer, primary_key=True)

    def __init__(self, movie_id, director):
        self.movie_id = movie_id
        self.director = director
# Define the Writer model to represent different writers associated with a movie
class Writer(db.Model):
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
    writer = db.Column(db.String(25))
    id = db.Column(db.Integer, primary_key=True)

    def __init__(self, movie_id, writer):
        self.movie_id = movie_id
        self.writer = writer
# Define the Actor model to represent different actors associated with a movie
class Actor(db.Model):
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
    actor = db.Column(db.String(25))
    id = db.Column(db.Integer, primary_key=True)

    def __init__(self, movie_id, actor):
        self.movie_id = movie_id
        self.actor = actor
# Define the WatchedMovie model to represent which movies users have watched
class WatchedMovie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
    timestamp = db.Column(db.DateTime(timezone=True), default =func.now())

    def __init__(self, user_id, movie_id):
        self.user_id = user_id
        self.movie_id = movie_id
# Define the Review model to represent reviews written by users for movies
class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))
    timestamp = db.Column(db.DateTime(timezone=True), default =func.now())
    review_text = db.Column(db.Text)

    def __init__(self, user_id, movie_id, review_text):
        self.user_id = user_id
        self.movie_id = movie_id
        self.review_text = review_text
# Define the Recommendation model to represent movie recommendations for users
class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))

    def __init__(self, user_id, movie_id):
        self.user_id = user_id
        self.movie_id = movie_id
#  Friend model to represent user friendships
class Friend(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id_1 = db.Column(db.Integer, db.ForeignKey('user.id'))
    user_id_2 = db.Column(db.Integer)

    def __init__(self, user_id_1, user_id_2):
        self.user_id_1 = user_id_1
        self.user_id_2 = user_id_2

class NotInterested(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.movie_id'))

    def __init__(self, user_id, movie_id):
        self.user_id = user_id
        self.movie_id = movie_id

