SQLALCHEMY_DATABASE_URI = 'postgresql+psycopg2://{user}:{password}@{host}/{db}'.format(**{
    'user': 'postgres',
    'password': 'himitu',
    'host': 'localhost:5432',
    'db': 'flask_deckmaker',
})
SQLALCHEMY_TRACK_MODIFICATIONS = False