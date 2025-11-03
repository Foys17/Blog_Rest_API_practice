from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'authors', views.AuthorViewSet)
router.register(r'tags',views.TagViewSet)
router.register(r'articles',views.ArticleViewSet)
router.register(r'comments',views.CommentViewSet)

urlpatterns = [
                    path('', include(router.urls)),
                ]