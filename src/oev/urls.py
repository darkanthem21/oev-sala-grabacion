from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path
from django.views.generic import RedirectView

from agenda import views as agenda
from configuracion import views as configuracion
from personas import views
from personas.models import Rol
from solicitudes import views as solicitudes
from uso import views as uso
from uso.checkout import views as checkout

DIAS_DEL_ENLACE = settings.PASSWORD_RESET_TIMEOUT // 86400

urlpatterns = [
    path("", views.panel, name="panel"),
    path("solicitar/", include("solicitudes.urls")),
    path("validador/", solicitudes.panel_validador, name="panel_validador"),
    path("validador/resolver/", solicitudes.resolver_solicitud, name="resolver_solicitud"),
    # US-11: el validador y el administrador comparten historial, así que no
    # cuelga de /validador/ ni de /configuracion/.
    path("validacion/historial/", solicitudes.historial_validacion, name="historial_validacion"),
    path("validacion/historial/<int:solicitud_id>/", solicitudes.resolucion, name="historial_resolucion"),
    # La puerta del solicitante vivió acá; se redirige para no romper enlaces.
    path("login/", RedirectView.as_view(pattern_name="login_solicitante", permanent=True, query_string=True)),
    path("logout/", auth.LogoutView.as_view(next_page="login_solicitante"), name="logout"),
    # US-01 AC6: las cuatro vistas de recuperación las trae Django, con enlace
    # firmado y sin tabla propia. Nosotros solo ponemos las plantillas. El código
    # de 6 dígitos que lo reemplaza (AC7, ADR-01-01) todavía no está implementado.
    path("clave/", auth.PasswordResetView.as_view(
        template_name="personas/clave_pedir.html",
        email_template_name="personas/clave_correo.txt",
        subject_template_name="personas/clave_asunto.txt",
        extra_email_context={"dias": DIAS_DEL_ENLACE},
        success_url="/clave/enviada/"), name="password_reset"),
    path("clave/enviada/", auth.PasswordResetDoneView.as_view(
        template_name="personas/clave_enviada.html",
        extra_context={"dias": DIAS_DEL_ENLACE, "puertas": views.PUERTAS}), name="password_reset_done"),
    path("clave/<uidb64>/<token>/", views.ClaveNueva.as_view(
        template_name="personas/clave_nueva.html",
        extra_context={"largo": settings.LARGO_MINIMO_CLAVE},
        success_url="/clave/lista/"), name="password_reset_confirm"),
    path("clave/lista/", auth.PasswordResetCompleteView.as_view(
        template_name="personas/clave_lista.html",
        extra_context={"puertas": views.PUERTAS}), name="password_reset_complete"),
    # US-04. Cada pestaña del panel la sirve su propio módulo: los bloques son de
    # agenda, así `configuracion` sigue sin depender de nadie (docs/diagramas.md,
    # Arquitectura). El cascarón con las pestañas es una plantilla compartida.
    # US-08 AC5: una puerta por rol, todas en `<rol>/entrar/`. Solo la del
    # solicitante se enlaza desde el sitio público. Todas reusan `entrar`, así que
    # comparten plantilla, autenticación, bloqueo por intentos y recuperación de
    # clave. Lo que cambia es el título, el grupo que dejan pasar, el panel al
    # que llevan y cómo se ven: `puerta` elige el color del rol y `nombre` es lo
    # que dice el panel de la izquierda.
    path(
        "solicitante/entrar/",
        views.entrar,
        {"ruta": "login_solicitante", "rol": Rol.SOLICITANTE, "destino": "solicitar",
         "titulo": "Ingreso de solicitantes", "puerta": "solicitante", "nombre": "Solicitantes"},
        name="login_solicitante",
    ),
    path(
        "configuracion/entrar/",
        views.entrar,
        {"ruta": "login_gestion", "rol": Rol.ADMINISTRADOR, "destino": "panel_bloques",
         "titulo": "Ingreso de administración", "puerta": "gestion", "nombre": "Administración"},
        name="login_gestion",
    ),
    path(
        "validacion/entrar/",
        views.entrar,
        {"ruta": "login_validacion", "rol": Rol.VALIDADOR, "destino": "panel_validador",
         "titulo": "Ingreso de validadores", "puerta": "validacion", "nombre": "Validación"},
        name="login_validacion",
    ),
    path(
        "apoyo/entrar/",
        views.entrar,
        {"ruta": "login_apoyo", "rol": Rol.APOYO, "destino": "panel_apoyo",
         "titulo": "Ingreso del personal de apoyo", "puerta": "apoyo", "nombre": "Personal de apoyo"},
        name="login_apoyo",
    ),
    # US-08 (ADR-08-03): puerta de la cuenta técnica, que no tiene rol. Lleva a
    # /admin/ con el mismo bloqueo por intentos.
    path(
        "soporte/entrar/",
        views.entrar,
        {"ruta": "login_soporte", "rol": None, "destino": "admin:index",
         "titulo": "Ingreso de soporte técnico", "puerta": "gestion", "nombre": "Soporte técnico"},
        name="login_soporte",
    ),
    path("apoyo/", uso.bloques, name="panel_apoyo"),
    path("apoyo/incidencias/", checkout.historial_incidencias_apoyo, name="historial_incidencias_apoyo"),
    path("apoyo/checkout/<str:codigo>/", checkout.checkout, name="checkout_apoyo"),
    path("apoyo/checkout/<str:codigo>/editar/", checkout.editar_checkout, name="editar_checkout"),
    path("apoyo/checkout/<str:codigo>/integridad/", checkout.reporte_integridad, name="reporte_integridad"),
    path("apoyo/evidencia/<int:pk>/", checkout.foto_integridad, name="foto_integridad"),
    path("apoyo/cierre/<int:pk>/foto/", checkout.foto_cierre, name="foto_cierre"),
    path("configuracion/checkout/", checkout.editor_checkout, name="panel_checkout"),
    path("configuracion/checkout/historial/", checkout.historial_checkout, name="historial_checkout"),
    path("configuracion/checkout/historial/<int:pk>/pdf/", checkout.pdf_checkout, name="pdf_checkout"),
    path("configuracion/checkout/incidencias/", checkout.incidencias_checkout_admin, name="incidencias_checkout_admin"),
    path("configuracion/checkout/incidencias/<int:pk>/", checkout.detalle_incidencias_admin, name="detalle_incidencias_admin"),
    path("configuracion/checkout/incidencias/<int:pk>/pdf/", checkout.pdf_incidencias_admin, name="pdf_incidencias_admin"),
    path("configuracion/checkout/preview/", checkout.preview_checkout, name="preview_checkout"),
    path("configuracion/", RedirectView.as_view(pattern_name="panel_bloques")),
    path("configuracion/bloques/", agenda.bloques, name="panel_bloques"),
    path("configuracion/bloques/editar/", agenda.editar_bloque, name="editar_bloque"),
    path("configuracion/bloqueos/", agenda.editar_bloqueo, name="editar_bloqueo"),
    path("configuracion/areas/", views.areas, name="panel_areas"),
    path("configuracion/usuarios/", views.usuarios, name="panel_usuarios"),
    path("configuracion/usuarios/nueva/", views.usuario, name="panel_usuario_nuevo"),
    path("configuracion/usuarios/cargar/", views.cargar_usuarios, name="panel_usuarios_cargar"),
    path("configuracion/usuarios/plantilla.csv", views.plantilla_usuarios, name="panel_usuarios_plantilla"),
    path("configuracion/usuarios/<int:pk>/", views.usuario, name="panel_usuario"),
    path("configuracion/reglas/", configuracion.reglas, name="panel_reglas"),
    path("configuracion/validacion/", solicitudes.panel_validacion_admin, name="panel_validacion"),
    # US-12: la pestaña la sirve `uso`, porque cuenta check-outs; la dirección y
    # el nombre son los de US-10, para no romper enlaces.
    path("configuracion/sanciones/", uso.sanciones, name="panel_sanciones"),
    path("configuracion/sanciones/<int:usuario_id>/", uso.sanciones_de, name="sanciones_de"),
    path("configuracion/indicadores/", uso.panel_indicadores, name="panel_indicadores"),
    # El formulario de ingreso del admin no bloquea por intentos. Se entra por la
    # puerta de soporte, que vuelve por `next`.
    path("admin/login/", RedirectView.as_view(pattern_name="login_soporte", query_string=True)),
    path("admin/", admin.site.urls),
]
