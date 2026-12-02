from django.db import transaction

from apps.crm.models import Contact, Customer, Note, Tag


class CustomerService:

    @staticmethod
    @transaction.atomic
    def create(organization, **data):
        tags = data.pop("tags", None)
        customer = Customer.objects.create(organization=organization, **data)
        if tags:
            customer.tags.set(tags)
        return customer

    @staticmethod
    @transaction.atomic
    def update(customer, **data):
        tags = data.pop("tags", None)
        for key, value in data.items():
            setattr(customer, key, value)
        customer.save()
        if tags is not None:
            customer.tags.set(tags)
        return customer

    @staticmethod
    def delete(customer):
        customer.soft_delete()


class NoteService:

    @staticmethod
    def create(customer, author, content):
        return Note.objects.create(customer=customer, author=author, content=content)


class ContactService:

    @staticmethod
    @transaction.atomic
    def create(customer, **data):
        if data.get("is_primary"):
            customer.contacts.update(is_primary=False)
        return Contact.objects.create(customer=customer, **data)

    @staticmethod
    @transaction.atomic
    def update(contact, **data):
        if data.get("is_primary"):
            contact.customer.contacts.exclude(pk=contact.pk).update(is_primary=False)
        for key, value in data.items():
            setattr(contact, key, value)
        contact.save()
        return contact


class TagService:

    @staticmethod
    def create(organization, **data):
        return Tag.objects.create(organization=organization, **data)
