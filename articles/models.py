from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission

# Create your models here.

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('reader', 'Reader'),
        ('editor', 'Editor'),
        ('journalist', 'Journalist'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    subscriptions_to_publishers = models.ManyToManyField(
        'Publisher', blank=True
    )
    subscriptions_to_journalists = models.ManyToManyField(
        'self', blank=True, symmetrical=False
    )

    # Override default groups and permissions to avoid reverse accessor clashes
    groups = models.ManyToManyField(
        Group,
        related_name='customuser_set',  
        blank=True
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_set',  
        blank=True
    )

    def __str__(self):
        return self.username

class Publisher(models.Model):
    name = models.CharField(max_length=100)
    editors = models.ManyToManyField(CustomUser, related_name='editor_publishers')
    journalists = models.ManyToManyField(CustomUser, related_name='journalist_publishers')
    
    def __str__(self):
        return self.name

class Article(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE)
    approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Newsletter(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

