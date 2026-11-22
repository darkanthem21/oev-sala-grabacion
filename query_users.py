import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'oev.settings')
django.setup()

from django.contrib.auth import get_user_model
from personas.models import Rol
from django.contrib.auth.models import Group

User = get_user_model()

print("--- Usuarios por Rol ---")

# Roles del sistema
roles = [
    Rol.ADMINISTRADOR,
    Rol.VALIDADOR,
    Rol.APOYO,
    Rol.SOLICITANTE,
]

# Superadmins (is_superuser)
superadmins = User.objects.filter(is_superuser=True)
print(f"Superadmins: {[u.email for u in superadmins]}")

for rol in roles:
    users = User.objects.filter(groups__name=rol)
    print(f"{rol}: {[u.email for u in users]}")
