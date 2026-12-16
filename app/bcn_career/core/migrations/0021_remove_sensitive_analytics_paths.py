from django.db import migrations
from django.db.models import Q


def remove_sensitive_paths(apps, schema_editor):
    # Historical counters stored request.path; token routes and member IDs
    # must not survive in analytics. Do not print or export their values.
    sensitive = Q()
    for prefix in ('/confirm-email/', '/reset/', '/newsletter/', '/feedback/',
                   '/talent/', '/network/', '/results/'):
        sensitive |= Q(path__startswith=prefix)
    for name in ('PageViewDaily', 'VisitSourceDaily'):
        model = apps.get_model('core', name)
        model.objects.using(schema_editor.connection.alias).filter(sensitive).exclude(
            path__in=['/results/', '/network/']
        ).delete()


class Migration(migrations.Migration):
    dependencies = [('core', '0020_visitsourcedaily')]
    operations = [migrations.RunPython(remove_sensitive_paths, migrations.RunPython.noop)]
