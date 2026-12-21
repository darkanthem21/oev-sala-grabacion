"""Los avisos que el sistema le manda a las personas.

Por ahora cada aviso sale directo por correo, con el backend que diga
`settings.EMAIL_BACKEND` (en desarrollo, la consola). La bandeja de salida del
README llega cuando haga falta reintentar, y entonces cambia este archivo y
ningún otro.
"""
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string


def avisar(correo, asunto, plantilla, contexto):
    """Un correo de texto plano a una persona, armado con una plantilla de
    `notificaciones/templates/notificaciones/`."""
    send_mail(asunto, render_to_string(plantilla, contexto), None, [correo])


def avisar_al_confirmar(correo, asunto, plantilla, contexto):
    """`avisar` cuando la transacción se confirma. Si el correo no sale, queda en
    el log y lo que hizo la persona sigue en pie. Va con lambda y no con
    functools.partial: con robust=True, Django anota el error con
    `__qualname__`, que partial no tiene, y la página caía con un 500."""
    transaction.on_commit(lambda: avisar(correo, asunto, plantilla, contexto), robust=True)
