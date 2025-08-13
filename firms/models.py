from django.db import models

class Firm(models.Model):
    business_name = models.CharField(max_length=255, blank=True, null=True)
    address = models.CharField(max_length=500, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    borough = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.business_name or "No name"