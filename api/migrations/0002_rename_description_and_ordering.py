from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0001_initial'),
    ]

    operations = [
        migrations.RenameField(
            model_name='todo',
            old_name='descriptions',
            new_name='description',
        ),
        migrations.AlterField(
            model_name='todo',
            name='description',
            field=models.CharField(blank=True, default='', max_length=250),
        ),
        migrations.AlterModelOptions(
            name='todo',
            options={'ordering': ['-created_at', '-id']},
        ),
    ]
