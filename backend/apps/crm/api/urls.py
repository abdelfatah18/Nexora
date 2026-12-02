from django.urls import path

from .views.contact import CustomerContactDetailView, CustomerContactsView
from .views.customer import CustomerDetailView, CustomerListCreateView
from .views.note import CustomerNoteDetailView, CustomerNotesView
from .views.tag import TagDetailView, TagListCreateView

urlpatterns = [
    path("customers/", CustomerListCreateView.as_view(), name="customer-list-create"),
    path("customers/<uuid:customer_id>/", CustomerDetailView.as_view(), name="customer-detail"),
    path("customers/<uuid:customer_id>/notes/", CustomerNotesView.as_view(), name="customer-notes"),
    path(
        "customers/<uuid:customer_id>/notes/<uuid:note_id>/",
        CustomerNoteDetailView.as_view(),
        name="customer-note-detail",
    ),
    path("customers/<uuid:customer_id>/contacts/", CustomerContactsView.as_view(), name="customer-contacts"),
    path(
        "customers/<uuid:customer_id>/contacts/<uuid:contact_id>/",
        CustomerContactDetailView.as_view(),
        name="customer-contact-detail",
    ),
    path("tags/", TagListCreateView.as_view(), name="tag-list-create"),
    path("tags/<uuid:tag_id>/", TagDetailView.as_view(), name="tag-detail"),
]
