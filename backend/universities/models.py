# backend/universities/models.py
from django.db import models

class University(models.Model):
    name = models.CharField(max_length=512)
    country = models.CharField(max_length=256)
    state_province = models.CharField(max_length=256, null=True, blank=True)

    # convenience: store first web_page as a string
    website = models.CharField(max_length=1000, blank=True, default="")

    # store lists returned by the API
    # Django 3.1+ provides JSONField which works on Postgres and SQLite
    try:
        # Django >= 3.1
        from django.db.models import JSONField
    except Exception:
        JSONField = models.JSONField  # fallback

    domains = JSONField(null=True, blank=True, default=list)
    web_pages = JSONField(null=True, blank=True, default=list)

    alpha_two_code = models.CharField(max_length=8, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # class Meta:
    #     ordering = ["name"]
        # remove unique_together if it causes migration issues; add later after dedupe
        # unique_together = ("name", "country", "website")

    def __str__(self):
        return f"{self.name} — {self.country}"
