from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import (
    login_required,
    permission_required,
    user_passes_test,
)
from django.contrib.auth import login, logout

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Article, Publisher
from .forms import ArticleForm, CustomUserCreationForm, PublisherForm
from .serializers import ArticleSerializer


# ---------------------------
# Role check helpers
# ---------------------------

def is_editor(user):
    """
    Return True if the user is authenticated and has the 'editor' role.
    """
    return user.is_authenticated and getattr(user, 'role', None) == 'editor'


def is_journalist(user):
    """
    Return True if the user is authenticated and has the 'journalist' role.
    """
    return user.is_authenticated and getattr(user, 'role', None) == 'journalist'


# ---------------------------
# Registration
# ---------------------------

def register(request):
    """
    Handle user registration. On successful registration, log the user in
    and redirect to the home page.
    """
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = CustomUserCreationForm()
    return render(request, "register.html", {"form": form})


# ---------------------------
# Homepage
# ---------------------------

def home(request):
    """
    Display the homepage with articles.
    - Readers see a personalised feed from their subscriptions.
    - Other roles and guests see all approved articles.
    """
    if (
        request.user.is_authenticated
        and getattr(request.user, 'role', None) == 'reader'
    ):
        articles = (
            Article.objects.filter(
                approved=True,
                publisher__in=request.user.subscriptions_to_publishers.all(),
            )
            | Article.objects.filter(
                approved=True,
                author__in=request.user.subscriptions_to_journalists.all(),
            )
        ).distinct()
    else:
        articles = Article.objects.filter(approved=True)

    return render(request, 'homepage.html', {'articles': articles})


# ---------------------------
# Article detail
# ---------------------------

def article_detail(request, pk):
    """
    Display the details of a single article.
    """
    article = get_object_or_404(Article, pk=pk)
    return render(request, "article_detail.html", {"article": article})


# ---------------------------
# Create article (journalists only)
# ---------------------------

@login_required
@user_passes_test(is_journalist)
def create_article(request):
    """
    Allow journalists to create a new article.
    """
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            return redirect('home')
    else:
        form = ArticleForm()
    return render(request, 'create_article.html', {'form': form})


# ---------------------------
# Create publisher (editors only)
# ---------------------------

@login_required
@user_passes_test(is_editor)
def create_publisher(request):
    """
    Allow editors to create a new publisher.
    """
    if request.method == 'POST':
        form = PublisherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = PublisherForm()
    return render(request, 'create_publisher.html', {'form': form})


# ---------------------------
# Editor dashboard
# ---------------------------

@login_required
@user_passes_test(is_editor)
def editor_dashboard(request):
    """
    Display all unapproved articles for editors to review.
    """
    articles = Article.objects.filter(approved=False)
    return render(request, 'editor_dashboard.html', {'articles': articles})


# ---------------------------
# Approve article
# ---------------------------

@login_required
@permission_required('articles.change_article', raise_exception=True)
def approve_article(request, article_id):
    """
    Approve an article and redirect to the editor dashboard.
    """
    article = get_object_or_404(Article, id=article_id)
    article.approved = True
    article.save()
    return redirect('editor_dashboard')


# ---------------------------
# API: Subscribed articles
# ---------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_subscribed_articles(request):
    """
    API endpoint returning articles from a reader's subscriptions.
    """
    user = request.user
    if getattr(user, 'role', None) == 'reader':
        articles = (
            Article.objects.filter(
                publisher__in=user.subscriptions_to_publishers.all(),
                approved=True,
            )
            | Article.objects.filter(
                author__in=user.subscriptions_to_journalists.all(),
                approved=True,
            )
        ).distinct()
        serializer = ArticleSerializer(articles, many=True)
        return Response(serializer.data)
    return Response({'detail': 'Not a reader'}, status=403)


# ---------------------------
# Subscriptions page
# ---------------------------

@login_required
def subscriptions(request):
    """
    Display the user's current subscriptions to publishers and journalists.
    """
    publishers_manager = getattr(
        request.user, 'subscriptions_to_publishers', None
    )
    journalists_manager = getattr(
        request.user, 'subscriptions_to_journalists', None
    )

    publishers = publishers_manager.all() if hasattr(
        publishers_manager, 'all'
    ) else []
    journalists = journalists_manager.all() if hasattr(
        journalists_manager, 'all'
    ) else []

    return render(
        request,
        'subscriptions.html',
        {'publishers': publishers, 'journalists': journalists},
    )


# ---------------------------
# Optional: Logout view
# ---------------------------

@login_required
def logout_view(request):
    """
    Log out the current user and redirect to the home page.
    """
    logout(request)
    return redirect('home')




