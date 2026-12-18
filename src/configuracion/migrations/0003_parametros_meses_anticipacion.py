import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('configuracion', '0002_parametros_semanas_desfase'),
    ]

    operations = [
        migrations.AddField(
            model_name='parametros',
            name='meses_anticipacion',
            field=models.PositiveSmallIntegerField(default=4, validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(12)], verbose_name='anticipación máxima'),
        ),
    ]
