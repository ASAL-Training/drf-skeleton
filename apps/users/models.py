from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Project user model. Starts identical to Django's User, plus a unique email.
    Add fields here as the project needs them.
    """

    email = models.EmailField(unique=True)

    def __str__(self):
        return self.username
