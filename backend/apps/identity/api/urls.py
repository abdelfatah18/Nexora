from django.urls import path

from .views.auth import RegisterView
from .views.auth import LoginView
from .views.user import CurrentUserView

urlpatterns = [
    path(
        "auth/register/",
        RegisterView.as_view(),
        name="register",
    ),

    path(
        "auth/login/",
        LoginView.as_view(),
        name="login",
    ),
    
    path(
    "auth/me/",
    CurrentUserView.as_view(),
    name="current-user",
),
]