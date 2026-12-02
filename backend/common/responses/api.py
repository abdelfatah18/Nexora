from rest_framework.response import Response


def success_response(
    data=None,
    message="Success",
    status_code=200,
):
    return Response(
        {
            "success": True,
            "message": message,
            "data": data,
        },
        status=status_code,
    )


def error_response(
    errors=None,
    message="Error",
    status_code=400,
):
    return Response(
        {
            "success": False,
            "message": message,
            "errors": errors,
        },
        status=status_code,
    )

def paginated_response(queryset, request, serializer_class, message="Success", context=None):
    from common.pagination import StandardResultsPagination

    paginator = StandardResultsPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = serializer_class(page, many=True, context=context or {})

    return Response(
        {
            "success": True,
            "message": message,
            "data": serializer.data,
            "pagination": {
                "count": paginator.page.paginator.count,
                "page": paginator.page.number,
                "page_size": paginator.get_page_size(request),
                "next": paginator.get_next_link(),
                "previous": paginator.get_previous_link(),
            },
        }
    )
