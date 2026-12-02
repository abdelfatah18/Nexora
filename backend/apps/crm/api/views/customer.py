from rest_framework import status
from rest_framework.views import APIView

from apps.crm.api.serializers.customer import (
    CustomerDetailSerializer,
    CustomerSerializer,
)
from apps.crm.selectors.customer import CustomerSelector
from apps.crm.services.customer import CustomerService
from apps.organizations.constants import OrganizationRole
from apps.organizations.permissions.tenant import HasOrganizationRole
from common.responses.api import paginated_response, success_response


class CustomerListCreateView(APIView):
    permission_classes = (HasOrganizationRole,)

    def get(self, request):
        customers = CustomerSelector.list(request.organization, request.query_params)
        return paginated_response(
            customers,
            request,
            CustomerSerializer,
            message="Customers fetched successfully",
            context={"organization": request.organization},
        )

    def post(self, request):
        serializer = CustomerSerializer(
            data=request.data, context={"organization": request.organization}
        )
        serializer.is_valid(raise_exception=True)

        customer = CustomerService.create(
            organization=request.organization,
            **serializer.validated_data,
        )

        return success_response(
            data=CustomerSerializer(
                customer, context={"organization": request.organization}
            ).data,
            message="Customer created successfully",
            status_code=status.HTTP_201_CREATED,
        )


class CustomerDetailView(APIView):
    permission_classes = (HasOrganizationRole,)
    min_role_by_method = {"DELETE": OrganizationRole.MANAGER}

    def _get(self, request, customer_id):
        return CustomerSelector.get(
            customer_id=customer_id, organization=request.organization
        )

    def get(self, request, customer_id):
        customer = self._get(request, customer_id)
        return success_response(
            data=CustomerDetailSerializer(
                customer, context={"organization": request.organization}
            ).data,
            message="Customer fetched successfully",
        )

    def _save(self, request, customer_id, partial):
        customer = self._get(request, customer_id)
        serializer = CustomerSerializer(
            customer,
            data=request.data,
            partial=partial,
            context={"organization": request.organization},
        )
        serializer.is_valid(raise_exception=True)
        customer = CustomerService.update(customer, **serializer.validated_data)
        return success_response(
            data=CustomerSerializer(
                customer, context={"organization": request.organization}
            ).data,
            message="Customer updated successfully",
        )

    def put(self, request, customer_id):
        return self._save(request, customer_id, partial=False)

    def patch(self, request, customer_id):
        return self._save(request, customer_id, partial=True)

    def delete(self, request, customer_id):
        customer = self._get(request, customer_id)
        CustomerService.delete(customer)
        return success_response(message="Customer deleted successfully")
