from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("sample_project", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="book",
            name="subtitle",
            field=models.CharField(max_length=100, null=True),
        ),
        migrations.AlterField(
            model_name="book",
            name="title",
            field=models.CharField(max_length=200),
        ),
        migrations.CreateModel(
            name="Author",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=100)),
            ],
        ),
        migrations.AddIndex(
            model_name="author",
            index=models.Index(fields=["name"], name="author_name_idx"),
        ),
    ]
