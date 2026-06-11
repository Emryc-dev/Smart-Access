from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [("departments", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="Employee",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("first_name", models.CharField(max_length=100)),
                ("last_name", models.CharField(max_length=100)),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("phone", models.CharField(blank=True, max_length=40)),
                ("matricule", models.CharField(max_length=40, unique=True)),
                ("position", models.CharField(max_length=120)),
                ("photo", models.ImageField(blank=True, null=True, upload_to="employee_photos/")),
                ("face_data", models.JSONField(blank=True, null=True)),
                ("status", models.CharField(choices=[("active", "Active"), ("blocked", "Blocked"), ("inactive", "Inactive")], default="active", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("department", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="employees", to="departments.department")),
            ],
            options={"ordering": ["last_name", "first_name"]},
        ),
    ]
