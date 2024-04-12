from website import create_app
from website.models import Recommendation
from website import db

# Call the function to create the Flask app instance
app = create_app()

# Function to populate sample data
def populate_sample_data():
    with app.app_context():
        # Clear existing data
        db.session.query(Recommendation).delete()
        db.session.commit()
        
        # Add sample recommendations
        recommendations = [
            Recommendation(user_id=1, movie_id=1, title="Movie1"),
            Recommendation(user_id=1, movie_id=2, title="Movie2"),
            Recommendation(user_id=1, movie_id=3, title="Movie3"),
            Recommendation(user_id=1, movie_id=4, title="Movie4"),
            Recommendation(user_id=1, movie_id=5, title="Movie5"),
            Recommendation(user_id=1, movie_id=6, title="Movie6"),
            Recommendation(user_id=1, movie_id=7, title="Movie7"),
            Recommendation(user_id=1, movie_id=8, title="Movie8"),
            Recommendation(user_id=1, movie_id=9, title="Movie9"),
            Recommendation(user_id=1, movie_id=10, title="Movie10"),
        ]
        
        # Add sample data to the database
        db.session.add_all(recommendations)
        db.session.commit()
        print("Recommendations added to the database.")
# Check if this file is being executed directly
if __name__ == "__main__":
    # Call the function to populate sample data
    populate_sample_data()
    
    # Run the Flask application
    app.run(debug=True, port=5008)

