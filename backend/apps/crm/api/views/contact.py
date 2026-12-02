from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView

from apps.crm.api.serializers.contact import ContactSerializer
from apps.crm.models import Contact
from apps.crm.selectors.customer import CustomerSelector
from apps.crm.services.customer import ContactService
from apps.organizations.permissions.tenant import HasOrganizationRole
from common.responses.api import success_response


class CustomerContactsView(APIView):
    permission_classes = (HasOrganizationRole,)

    def get(self, request, customer_id):
        customer = CustomerSelector.get(customer_id, request.organization)
        return success_response(
            data=ContactSerializer(customer.contacts.all(), many=True).data,
            message="Contacts fetched successfully",
        )

    def post(self, request, customer_id):
        customer = CustomerSelector.get(customer_id, request.organization)
        serializer = ContactSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contact = ContactService.create(customer, **serializer.validated_data)
        return success_response(
            data=ContactSerializer(contact).data,
            message="Contact created successfully",
            status_code=status.HTTP_201_CREATED,
        )


class CustomerContactDetailView(APIView):
    permission_classes = (HasOrganizationRole,)

    def _get(self, request, customer_id, contact_id):
        customer = CustomerSelector.get(customer_id, request.organization)
        return get_object_or_404(Contact, id=contact_id, customer=customer)

    def patch(self, request, customer_id, contact_id):
        contact = self._get(request, customer_id, contact_id)
        serializer = ContactSerializer(contact, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        contact = ContactService.update(contact, **serializer.validated_data)
        return success_response(
            data=ContactSerializer(contact).data, message="Contact updated successfully"
        )

    def delete(self, request, customer_id, contact_id):
        self._get(request, customer_id, contact_id).delete()
        return success_response(message="Contact deleted successfully")
