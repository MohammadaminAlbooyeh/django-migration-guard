from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("sample_project", "0002_safe")]

    operations = [
        migrations.AddIndex(
            model_name="book",
            index=models.Index(fields=["title"], name="book_title_idx"),
        ),
        migrations.AlterField(
            model_name="book",
            name="published",
            field=models.IntegerField(default=0),
        ),
        migrations.AddConstraint(
            model_name="book",
            constraint=models.UniqueConstraint(fields=["title"], name="uniq_title"),
        ),
        migrations.RunSQL("SELECT 1"),
        migrations.RemoveField(model_name="book", name="subtitle"),
    ]
