from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static  

urlpatterns = [
    path("", views.index, name="index"),

    path("login/", views.loginpage, name="login"),
    path("logout/", views.logoutuser, name="logout"),
    path("register/", views.registerpage, name="register"),

    path("post/new/", views.create_post, name="create_post"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
    path("post/<int:pk>/like/", views.like_post, name="like_post"),

    path('post/<int:pk>/edit/', views.post_update, name='post_update'),
    path('post/<int:pk>/delete/', views.post_delete, name='post_delete'),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
