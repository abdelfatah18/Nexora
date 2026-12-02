import django.db.models.deletion
from django.db import migrations, models


def assign_tags_to_organizations(apps, schema_editor):
    """Tags used to be global. Give each existing tag to the organization(s)
    whose customers use it; unused tags are dropped."""
    Tag = apps.get_model("crm", "Tag")
    Customer = apps.get_model("crm", "Customer")

    for tag in list(Tag.objects.all()):
        org_ids = list(
            Customer.objects.filter(tags=tag)
            .values_list("organization_id", flat=True)
            .distinct()
        )
        if not org_ids:
            tag.delete()
            continue

        first, *others = org_ids
        for org_id in others:
            clone = Tag.objects.create(
                name=tag.name, color=tag.color, organization_id=org_id
            )
            for customer in Customer.objects.filter(tags=tag, organization_id=org_id):
                customer.tags.remove(tag)
                customer.tags.add(clone)

        tag.organization_id = first
        tag.save()


class Migration(migrations.Migration):

    dependencies = [
        ("crm", "0002_tag_customer_deleted_at_customer_is_deleted_contact_and_more"),
        ("organizations", "0002_alter_membership_role"),
    ]

    operations = [
        migrations.AlterField(
            model_name="tag",
            name="name",
            field=models.CharField(max_length=100),
        ),
        migrations.AddField(
            model_name="tag",
            name="organization",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="tags",
                to="organizations.organization",
            ),
        ),
        migrations.RunPython(assign_tags_to_organizations, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="tag",
            name="organization",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="tags",
                to="organizations.organization",
            ),
        ),
        migrations.AlterModelOptions(
            name="tag",
            options={"ordering": ["name"]},
        ),
        migrations.AddConstraint(
            model_name="tag",
            constraint=models.UniqueConstraint(
                fields=("organization", "name"),
                name="uniq_tag_name_per_organization",
            ),
        ),
    ]
