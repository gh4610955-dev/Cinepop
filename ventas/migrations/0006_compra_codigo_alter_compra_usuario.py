
import uuid
import django.db.models.deletion

from django.conf import settings
from django.db import migrations, models


def generar_codigos(apps, schema_editor):
    Compra = apps.get_model('ventas', 'Compra')
    db = schema_editor.connection.alias

    for compra in Compra.objects.using(db).filter(
        codigo__isnull=True
    ).iterator():
        Compra.objects.using(db).filter(
            pk=compra.pk
        ).update(codigo=uuid.uuid4())


class Migration(migrations.Migration):

    dependencies = [
        ('ventas', '0005_compra_delete_venta'),
        migrations.swappable_dependency(
            settings.AUTH_USER_MODEL
        ),
    ]

    operations = [
        migrations.AddField(
            model_name='compra',
            name='codigo',
            field=models.UUIDField(
                null=True,
                editable=False
            ),
        ),

        migrations.RunPython(
            generar_codigos,
            migrations.RunPython.noop
        ),

        migrations.AlterField(
            model_name='compra',
            name='codigo',
            field=models.UUIDField(
                default=uuid.uuid4,
                unique=True,
                editable=False
            ),
        ),

        migrations.AlterField(
            model_name='compra',
            name='usuario',
            field=models.ForeignKey(
                to=settings.AUTH_USER_MODEL,
                on_delete=django.db.models.deletion.SET_NULL,
                null=True,
                blank=True
            ),
        ),
    ]
