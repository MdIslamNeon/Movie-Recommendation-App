from website import create_app 
# this works because the website folder is a python package due to the __init__.py file 

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5008) # this simply will run the flask application
    

