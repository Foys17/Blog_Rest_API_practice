# Django REST Framework Blog API Project

Ei project-ti ekta choto Blog API ja Django REST Framework (DRF) diye toiri kora. Ete total 4ti interconnected models (Author, Tag, Article, Comment) ache ebong tader jonno purno CRUD (Create, Read, Update, Delete) API endpoints toiri kora hoyeche.

## Features

* **Models:** 4ti database model ache:
    1.  `Author`: Jini article lekhen.
    2.  `Tag`: Article-er jonno bivinno keyword (e.g., "Python", "Django").
    3.  `Article`: Blog post, ja ekjon `Author`-er sathe `ForeignKey` ebong `Tag`-er sathe `ManyToManyField` diye shomporkito.
    4.  `Comment`: Article-er upor montobyo, ja `Article`-er sathe `ForeignKey` diye shomporkito.
* **API Endpoints:** Protyekta model-er jonno `ViewSet` use kore full REST API toiri kora.
* **Nested Serializers:** `GET` request-e shomporkito data (author-er details, tag list, comment list) nested object hishebe dekhano hoy.
* **Writeable Relationships:** `POST` ba `PUT` request-e shudhu ID (`author_id`, `tag_ids`) diye shomporkito object create ba update kora jay.

## Requirements

* Python 3.x
* Django
* Djangorestframework

## Project Setup (Step-by-Step)

Project-ti shuru theke shesh porjonto kivabe toiri kora hoyeche tar step-by-step guide niche dewa holo.

---

### Step 1: Project O App Toiri Kora

Prothome amra ekta notun Django project, tar vitore ekta app toiri korbo ebong settings configure korbo.

1.  Notun project toiri:
    ```bash
    django-admin startproject blog_api
    cd blog_api
    ```

2.  Notun app toiri:
    ```bash
    python manage.py startapp api
    ```

3.  Project settings update kora:
    * **File:** `blog_api/settings.py`
    * **Kaj:** `INSTALLED_APPS` list-e `rest_framework` ebong amader notun `api` app-ti add kora.
    * **Code:**
        ```python
        INSTALLED_APPS = [
            'django.contrib.admin',
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.messages',
            'django.contrib.staticfiles',
            
            # 3rd Party Apps
            'rest_framework',
            
            # Local Apps
            'api',
        ]
        ```

---

### Step 2: Models Toiri Kora

Ebar amra database-er structure toiri korbo.

* **File:** `api/models.py`
* **Kaj:** 4ti model-er jonno Python class define kora.
* **Code:**
    ```python
    from django.db import models

    # Model 1: Author
    class Author(models.Model):
        name = models.CharField(max_length=255)
        bio = models.TextField(blank=True)

        def __str__(self):
            return self.name

    # Model 2: Tag
    class Tag(models.Model):
        name = models.CharField(max_length=100, unique=True)

        def __str__(self):
            return self.name

    # Model 3: Article (Author o Tag er sathe connected)
    class Article(models.Model):
        title = models.CharField(max_length=255)
        content = models.TextField()
        created_at = models.DateTimeField(auto_now_add=True)

        author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="articles")
        tags = models.ManyToManyField(Tag, related_name="articles", blank=True)

        def __str__(self):
            return self.title

    # Model 4: Comment (Article er sathe connected)
    class Comment(models.Model):
        content = models.TextField()
        created_at = models.DateTimeField(auto_now_add=True)
        
        article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="comments")

        def __str__(self):
            return f"Comment on {self.article.title}"
    ```

---

### Step 3: Database Migration

Model toiri korar por database-e shegulo apply kora.

```bash
python manage.py makemigrations
python manage.py migrate
```

---

### Step 4: Admin Panel-e Model Add Kora (Optional)

Django admin panel theke data dekha o manage korar jonno modelgulo register kora.

* **File:** `api/admin.py`
* **Kaj:** Shobgulo model import kore `admin.site.register()` kora.
* **Code:**
    ```python
    from django.contrib import admin
    from .models import Author, Tag, Article, Comment

    admin.site.register(Author)
    admin.site.register(Tag)
    admin.site.register(Article)
    admin.site.register(Comment)
    ```

---

### Step 5: Serializers Toiri Kora

API-te data kivabe JSON format-e show korbe ebong JSON data kivabe model-e convert hobe ta define kora.

* **File:** `api/serializers.py`
* **Kaj:** Protyekta model-er jonno `ModelSerializer` toiri kora. `ArticleSerializer`-e nested object (`author`, `tags`, `comments`) read-only hishebe ebong ID-based input (`author_id`, `tag_ids`) write-only hishebe define kora.
* **Code:**
    ```python
    from rest_framework import serializers
    from .models import Author, Tag, Article, Comment

    class AuthorSerializer(serializers.ModelSerializer):
        class Meta:
            model = Author
            fields = ['id', 'name', 'bio']

    class TagSerializer(serializers.ModelSerializer):
        class Meta:
            model = Tag
            fields = ['id', 'name']

    class CommentSerializer(serializers.ModelSerializer):
        class Meta:
            model = Comment
            fields = ['id', 'content', 'created_at', 'article']

    class ArticleSerializer(serializers.ModelSerializer):
        # GET request er jonno (Nested Output)
        author = AuthorSerializer(read_only=True)
        tags = TagSerializer(many=True, read_only=True)
        comments = CommentSerializer(many=True, read_only=True)

        # POST/PUT request er jonno (ID-based Input)
        author_id = serializers.PrimaryKeyRelatedField(
            queryset=Author.objects.all(), 
            source='author', 
            write_only=True
        )
        
        tag_ids = serializers.PrimaryKeyRelatedField(
            queryset=Tag.objects.all(), 
            source='tags', 
            many=True, 
            write_only=True,
            required=False  # Tag optional
        )

        class Meta:
            model = Article
            fields = [
                'id', 
                'title', 
                'content', 
                'created_at', 
                
                # Reading fields
                'author',  
                'tags',      
                'comments',   
                
                # Writing fields
                'author_id',
                'tag_ids'
            ]
    ```

---

### Step 6: Views Toiri Kora

API-er logic (e.g., kon data dekhabe, kivabe create hobe) define kora.

* **File:** `api/views.py`
* **Kaj:** Protyekta model-er jonno `ModelViewSet` toiri kora.
* **Code:**
    ```python
    from rest_framework import viewsets
    from .models import Author, Tag, Article, Comment
    from .serializers import AuthorSerializer, TagSerializer, ArticleSerializer, CommentSerializer

    class AuthorViewSet(viewsets.ModelViewSet):
        queryset = Author.objects.all()
        serializer_class = AuthorSerializer

    class TagViewSet(viewsets.ModelViewSet):
        queryset = Tag.objects.all()
        serializer_class = TagSerializer

    class ArticleViewSet(viewsets.ModelViewSet):
        queryset = Article.objects.all()
        serializer_class = ArticleSerializer

    class CommentViewSet(viewsets.ModelViewSet):
        queryset = Comment.objects.all()
        serializer_class = CommentSerializer
    ```

---

### Step 7: URLs Toiri Kora

Kon URL-e kon view cholbe ta define kora.

1.  **Prothome, `api` app-er jonno URL file toiri:**
    * **File:** `api/urls.py` (Ei file-ti notun toiri korte hobe)
    * **Kaj:** `DefaultRouter` use kore shobgulo ViewSet-ke register kora.
    * **Code:**
        ```python
        from django.urls import path, include
        from rest_framework.routers import DefaultRouter
        from .views import AuthorViewSet, TagViewSet, ArticleViewSet, CommentViewSet

        router = DefaultRouter()
        router.register(r'authors', AuthorViewSet)
        router.register(r'tags', TagViewSet)
        router.register(r'articles', ArticleViewSet)
        router.register(r'comments', CommentViewSet)

        urlpatterns = [
            path('', include(router.urls)),
        ]
        ```

2.  **Erpor, main project-er URL file update kora:**
    * **File:** `blog_api/urls.py`
    * **Kaj:** `api/` path-er jonno `api.urls`-ke include kora.
    * **Code:**
        ```python
        from django.contrib import admin
        from django.urls import path, include # 'include' import kora

        urlpatterns = [
            path('admin/', admin.site.urls),
            path('api/', include('api.urls')), # Ei line add kora
        ]
        ```

---

### Step 8: Project Run O Test Kora

Ekhon project-ti run korar pala.

```bash
python manage.py runserver
```