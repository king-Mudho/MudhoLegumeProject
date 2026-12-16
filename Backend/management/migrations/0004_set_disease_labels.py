from django.db import migrations

# Map the hand-entered disease rows to the classifier's machine labels and
# fix the "Angular Leaf Sport" typo in existing data.
NAME_TO_LABEL = [
    ("angular", "angular_leaf_spot", "Angular Leaf Spot"),
    ("rust", "bean_rust", "Bean Rust"),
]


def set_labels(apps, schema_editor):
    Disease = apps.get_model("management", "Disease")
    for needle, label, proper_name in NAME_TO_LABEL:
        if Disease.objects.filter(label=label).exists():
            continue
        disease = Disease.objects.filter(name__icontains=needle, label__isnull=True).first()
        if disease:
            disease.label = label
            disease.name = proper_name
            disease.save(update_fields=["label", "name"])


class Migration(migrations.Migration):
    dependencies = [("management", "0003_diagnosis_and_disease_label")]

    operations = [migrations.RunPython(set_labels, migrations.RunPython.noop)]
