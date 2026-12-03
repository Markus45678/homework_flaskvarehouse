class Config:
    SECRET_KEY = "local-practice-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///warehouse.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
