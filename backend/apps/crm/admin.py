from django.contrib import admin

from .models import Contact, Customer, Note, Tag


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "organization", "status", "is_deleted")
    list_filter = ("status", "source", "is_deleted")
    search_fields = ("first_name", "last_name", "email", "phone", "company")

    def get_queryset(self, request):
        return Customer.all_objects.all()


admin.site.register(Tag)
admin.site.register(Contact)
admin.site.register(Note)
