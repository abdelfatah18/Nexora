from django.urls import path

from .views.organization import OrganizationCreateView

urlpatterns = [
    path(
        "",
        OrganizationCreateView.as_view(),
        name="organization-create",
    ),
]