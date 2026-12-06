from django.contrib.auth.models import User
from django.db import models


# Modèle de Django par défault, stock une chaîne de caractères de longueur <= 100.
class Band(models.Model):
    name = models.fields.CharField(max_length=100)


class Score(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField()
    duration = models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.score}"
