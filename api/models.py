from django.db import models

# Create your models here.
class Author(models.Model):
    name = models.CharField(max_length=255)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=100,unique=True)

    def __str__(self):
        return self.name
    
class Article(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add = True)

    author = models.ForeignKey(Author,on_delete=models.CASCADE,related_name = "articles")

    tags = models.ManyToManyField(Tag,related_name="articles",blank = True)

    def __str__(self):
        return self.title
    

class Comment(models.Model):
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    article = models.ForeignKey(
        Article, 
        on_delete=models.CASCADE, 
        related_name="comments"
    )

    def __str__(self):
        return f"Comment on {self.article.title}"