from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView

from apps.crm.api.serializers.note import NoteSerializer
from apps.crm.models import Note
from apps.crm.selectors.customer import CustomerSelector
from apps.crm.services.customer import NoteService
from apps.organizations.constants import ROLE_RANK, OrganizationRole
from apps.organizations.permissions.tenant import HasOrganizationRole
from common.responses.api import paginated_response, success_response


class CustomerNotesView(APIView):
    permission_classes = (HasOrganizationRole,)

    def get(self, request, customer_id):
        customer = CustomerSelector.get(customer_id, request.organization)
        notes = Note.objects.select_related("author").filter(customer=customer)
        return paginated_response(notes.order_by("-created_at"), request, NoteSerializer,
                                  message="Notes fetched successfully")

    def post(self, request, customer_id):
        customer = CustomerSelector.get(customer_id, request.organization)
        serializer = NoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        note = NoteService.create(
            customer, request.user, serializer.validated_data["content"]
        )
        return success_response(
            data=NoteSerializer(note).data,
            message="Note created successfully",
            status_code=status.HTTP_201_CREATED,
        )


class CustomerNoteDetailView(APIView):
    """Authors edit/delete their own notes; managers and above can touch any."""

    permission_classes = (HasOrganizationRole,)

    def _get(self, request, customer_id, note_id):
        customer = CustomerSelector.get(customer_id, request.organization)
        note = get_object_or_404(
            Note.objects.select_related("author"), id=note_id, customer=customer
        )
        is_author = note.author_id == request.user.id
        is_manager = ROLE_RANK[request.membership.role] >= ROLE_RANK[OrganizationRole.MANAGER]
        if not (is_author or is_manager):
            raise PermissionDenied("You can only change your own notes.")
        return note

    def patch(self, request, customer_id, note_id):
        note = self._get(request, customer_id, note_id)
        serializer = NoteSerializer(note, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(data=serializer.data, message="Note updated successfully")

    def delete(self, request, customer_id, note_id):
        self._get(request, customer_id, note_id).delete()
        return success_response(message="Note deleted successfully")
