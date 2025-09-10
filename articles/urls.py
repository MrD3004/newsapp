#urls.py
from django.urls import path
from . import views 

urlpatterns = [
    path('', views.home, name='home'),
    path('articles/create/', views.create_article, name='create_article'),
    path("register/", views.register, name="register"),
    path("articles/<int:pk>/", views.article_detail, name="article_detail"),
    path('', views.get_subscribed_articles, name='get_subscribed_articles'),
    path('editor/', views.editor_dashboard, name='editor_dashboard'),
    path('approve/<int:article_id>/', views.approve_article, name='approve_article'),
    path('api/articles/', views.get_subscribed_articles, name='api_articles'),
    path('subscriptions/', views.subscriptions, name='subscriptions'),
    path('publishers/create/', views.create_publisher, name='create_publisher'),


]
