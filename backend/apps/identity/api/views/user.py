from rest_framework.views import APIView

from apps.identity.api.serializers.user import UserSerializer
from apps.organizations.api.serializers.membership import MyMembershipSerializer
from apps.organizations.models import Membership
from common.responses.api import success_response


class CurrentUserView(APIView):

    def get(self, request):
        memberships = Membership.objects.select_related("organization").filter(
            user=request.user, is_active=True, organization__is_active=True
        )
        return success_response(
            data={
                **UserSerializer(request.user).data,
                "organizations": MyMembershipSerializer(memberships, many=True).data,
            },
            message="Current user fetched successfully",
        )
