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
    author = AuthorSerializer(read_only=True)

    tags = TagSerializer(many=True, read_only = True)

    comments = CommentSerializer(many=True, read_only = True)

    author_id = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(), 
        source='author', 
        write_only=True
    )
    
    # This field will accept a list of IDs for tags.
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), 
        source='tags', 
        many=True, 
        write_only=True,
        required=False  # Make tags optional on creation
    )

    class Meta:
        model = Article
        fields = [
            'id',
            'title',
            'content',
            'created_at',
            'author',
            'tags',
            'comments',
            'author_id',
            'tag_ids'
        ]