from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('solicitudes', '0006_solicitud_recordatorio_y_cancelacion'),
    ]

    operations = [
        migrations.AddField(
            model_name='solicitud',
            name='sobre_bloques_por_solicitud',
            field=models.BooleanField(default=False, editable=False, verbose_name='supera el máximo de bloques por solicitud'),
        ),
        migrations.AddField(
            model_name='solicitud',
            name='sobre_tope_mensual',
            field=models.BooleanField(default=False, editable=False, verbose_name='supera el tope mensual'),
        ),
    ]
