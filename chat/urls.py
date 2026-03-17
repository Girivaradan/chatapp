from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('users/', views.user_list_view, name='user_list'),
    path('api/users/', views.user_list_api, name='user_list_api'),
    path('api/user-status/<int:user_id>/', views.user_status_api, name='user_status_api'),
    path('chat/<int:user_id>/', views.chat_view, name='chat'),
]
