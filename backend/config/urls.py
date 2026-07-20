from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "api/v1/",
        include("apps.core.api.urls"),
    ),

    path(
        "api/v1/",
        include("apps.identity.api.urls"),
    ),
    path(
    "api/v1/organizations/",
    include("apps.organizations.api.urls"),
),
]