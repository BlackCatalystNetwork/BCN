from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0019_pageviewdaily'),
    ]

    operations = [
        migrations.CreateModel(
            name='VisitSourceDaily',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('path', models.CharField(help_text='Page the visitor arrived on, without any query string', max_length=500)),
                ('date', models.DateField()),
                ('source', models.CharField(choices=[('search', 'Search engine'), ('bcn_website', 'BCN website'), ('social', 'Social media'), ('ai', 'AI assistant'), ('other', 'Another site')], max_length=20)),
                ('count', models.PositiveIntegerField(default=0)),
            ],
            options={
                'verbose_name': 'visit source (daily)',
                'verbose_name_plural': 'visit sources (daily)',
                'ordering': ['-date', '-count', 'path'],
                'constraints': [models.UniqueConstraint(fields=('path', 'date', 'source'), name='unique_visit_source_per_day')],
            },
        ),
    ]
