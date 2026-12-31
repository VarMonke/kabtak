import os

os.environ["DATABASE_URL"] = "sqlite://"  # in memory: tests never touch a real database
