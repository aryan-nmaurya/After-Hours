from django.db import models


class GameDefinition(models.Model):
    slug = models.SlugField(max_length=48, primary_key=True)
    name = models.CharField(max_length=80)
    tagline = models.CharField(max_length=160, default="")
    description = models.TextField(default="")
    min_players = models.PositiveSmallIntegerField(default=2)
    max_players = models.PositiveSmallIntegerField(default=20)
    supports_offline = models.BooleanField(default=True)
    supports_pass_and_play = models.BooleanField(default=True)
    supports_multi_device = models.BooleanField(default=True)
    supports_adult = models.BooleanField(default=True)
    phase = models.PositiveSmallIntegerField(default=1)
    accent_color = models.CharField(max_length=16, default="#8B5CF6")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["phase", "name"]

    def __str__(self):
        return self.name
