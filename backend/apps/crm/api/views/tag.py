from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.views import APIView

from apps.crm.api.serializers.tag import TagSerializer
from apps.crm.models import Tag
from apps.crm.services.customer import TagService
from apps.organizations.constants import OrganizationRole
from apps.organizations.permissions.tenant import HasOrganizationRole
from common.responses.api import success_response


class TagListCreateView(APIView):
    permission_classes = (HasOrganizationRole,)

    def get(self, request):
        tags = Tag.objects.filter(organization=request.organization)
        return success_response(
            data=TagSerializer(tags, many=True, context={"organization": request.organization}).data,
            message="Tags fetched successfully",
        )

    def post(self, request):
        serializer = TagSerializer(
            data=request.data, context={"organization": request.organization}
        )
        serializer.is_valid(raise_exception=True)
        tag = TagService.create(request.organization, **serializer.validated_data)
        return success_response(
            data=TagSerializer(tag, context={"organization": request.organization}).data,
            message="Tag created successfully",
            status_code=status.HTTP_201_CREATED,
        )


class TagDetailView(APIView):
    permission_classes = (HasOrganizationRole,)
    min_role_by_method = {"DELETE": OrganizationRole.MANAGER}

    def _get(self, request, tag_id):
        return get_object_or_404(Tag, id=tag_id, organization=request.organization)

    def patch(self, request, tag_id):
        tag = self._get(request, tag_id)
        serializer = TagSerializer(
            tag, data=request.data, partial=True, context={"organization": request.organization}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(data=serializer.data, message="Tag updated successfully")

    def delete(self, request, tag_id):
        self._get(request, tag_id).delete()
        return success_response(message="Tag deleted successfully")
