SECRET_KEY = "test"
INSTALLED_APPS = ["shop"]
# Nothing listens here: the tool must never connect.
DATABASES = {
    "default": {"ENGINE": "django.db.backends.postgresql", "NAME": "x", "HOST": "203.0.113.1"}
}
