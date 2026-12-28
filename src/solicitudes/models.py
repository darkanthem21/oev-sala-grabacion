from datetime import datetime, time, timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Exists, OuterRef, Prefetch, Q
from django.db.models.functions import TruncWeek
from django.utils import timezone

from agenda.models import impedimento, primera_fecha_pedible
from configuracion.models import Parametros
from personas.models import Area

# US-20: cuánto se puede corregir un check-out desde que se registró. Vive acá, y
# no en `uso`, porque la ausencia cuenta como inasistencia recién cuando vence.
PLAZO_CORRECCION = timedelta(minutes=10)


class SolicitudQuerySet(models.QuerySet):
    """Consultas del historial (US-09): qué es próxima, qué es anterior y en qué orden.

    Viven acá y no en la vista porque son reglas del dominio: los recordatorios
    de confirmación y la bandeja del validador van a necesitar la misma idea
    de "próxima".
    """

    def de(self, usuario):
        return self.filter(solicitante=usuario)

    def proximas(self, hoy):
        """Las de hoy en adelante, aunque la hora de hoy ya haya pasado: se
        separa por día calendario. La más cercana primero."""
        # El id desempata: sin un orden total, una fila podría repetirse o
        # saltarse entre páginas.
        return self.filter(fecha__gte=hoy).order_by("fecha", "id")

    def anteriores(self, hoy):
        """Las de días que ya pasaron. La más reciente primero."""
        return self.filter(fecha__lt=hoy).order_by("-fecha", "-id")

    def por_confirmar(self):
        """US-03 AC4: las aceptadas que entraron al plazo de confirmación y todavía
        se pueden confirmar. Mira la fecha y no solo la marca del recordatorio: si
        el correo falla o la tarea se detiene, el aviso en la página sale igual.
        Sin argumentos para que la plantilla la llame desde el usuario."""
        hoy = timezone.localdate()
        limite = hoy + timedelta(days=Parametros.cargar().plazo_confirmacion_dias)
        return self.filter(
            Q(estado_confirmacion=Solicitud.EstadoConfirmacion.PENDIENTE)
            | Q(estado_confirmacion=Solicitud.EstadoConfirmacion.NO_HABILITADA, fecha__lte=limite),
            estado_validacion=Solicitud.EstadoValidacion.ACEPTADA, fecha__gt=hoy,
        )

    def en_curso(self, hoy):
        """US-08 AC5: cuántas pendientes y cuántas reservas aceptadas sin cancelar
        quedan de hoy en adelante. La pestaña Usuarios lo pide por la relación
        inversa (`cuenta.solicitudes`), sin importar este módulo."""
        return self.proximas(hoy).aggregate(
            pendientes=models.Count("id", filter=models.Q(estado_validacion=Solicitud.EstadoValidacion.PENDIENTE)),
            reservas=models.Count("id", filter=models.Q(estado_validacion=Solicitud.EstadoValidacion.ACEPTADA)
                                  & ~models.Q(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)),
        )

    def resueltas(self):
        """US-11: lo que alguien aprobó o rechazó, sea validador o administrador.

        `resuelta_en` lo escriben services.resolver y, cuando el administrador
        saca horario, services.liberar, que rechaza la pendiente a su nombre.
        Las pendientes y las retiradas quedan fuera. La más reciente primero,
        con el id de desempate para que la paginación no repita filas.
        """
        return self.filter(resuelta_en__isnull=False).order_by("-resuelta_en", "-id")

    def inasistencias(self, hoy=None):
        """US-12: las reservas que cuentan como inasistencia, en SQL para que el
        panel de Sanciones las cuente en una subconsulta.

        Es la misma regla de `estado_clave` y `cancelar_cuenta_inasistencia`:
        una aceptada que llegó a su día sin confirmar ni cancelar («no
        confirmada»), una cancelada desde el lunes de su semana (US-03 AC6) y una
        confirmada con ausencia en el check-out de todos sus bloques (US-15 AC6).
        Las fechas se comparan en America/Santiago. Va con Exists y no con JOIN:
        una reserva de varios bloques es una sola inasistencia.
        """
        hoy = hoy or timezone.localdate()
        bloques = SolicitudBloque.objects.filter(solicitud=OuterRef("pk"))
        # Lo mismo que `SolicitudBloque.ausente`.
        sin_ausencia = bloques.exclude(
            reporte_checkout__asistio=False, reporte_checkout__registrado_en__lt=timezone.now() - PLAZO_CORRECCION)
        aceptada = self.filter(estado_validacion=Solicitud.EstadoValidacion.ACEPTADA)
        return aceptada.filter(
            Q(estado_confirmacion__in=[Solicitud.EstadoConfirmacion.NO_HABILITADA,
                                       Solicitud.EstadoConfirmacion.PENDIENTE], fecha__lte=hoy)
            | Q(estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA,
                cancelada_en__date__gte=TruncWeek("fecha"))
            | Q(Exists(bloques), ~Exists(sin_ausencia), estado_confirmacion=Solicitud.EstadoConfirmacion.CONFIRMADA)
        )

    def con_disputa(self):
        """US-06 AC2: marca en `en_disputa` las pendientes que comparten algún
        bloque, el mismo día, con otra pendiente (la regla de services._rivales)."""
        pendiente = Solicitud.EstadoValidacion.PENDIENTE
        rivales = SolicitudBloque.objects.filter(
            bloque=OuterRef("bloque"), solicitud__fecha=OuterRef("solicitud__fecha"),
            solicitud__estado_validacion=pendiente,
        ).exclude(solicitud=OuterRef("solicitud"))
        return self.annotate(en_disputa=Exists(SolicitudBloque.objects.filter(
            Exists(rivales), solicitud=OuterRef("pk"), solicitud__estado_validacion=pendiente,
        )))

    def con_detalle(self):
        """Con lo que dibuja la tabla: el área y los bloques con su hora y su
        check-out, en dos consultas para toda la página."""
        return self.select_related("area").prefetch_related(Prefetch(
            "solicitudes_bloques",
            queryset=SolicitudBloque.objects.select_related("bloque", "reporte_checkout").order_by("bloque__inicio"),
        ))


class Solicitud(models.Model):
    """Representa la solicitud de reserva de la sala de grabación (US-02)."""

    class EstadoValidacion(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        ACEPTADA = "ACEPTADA", "Aceptada"
        RECHAZADA = "RECHAZADA", "Rechazada"
        # La retiró quien la pidió antes de que el validador decidiera (US-09).
        RETIRADA = "RETIRADA", "Retirada"

    class EstadoConfirmacion(models.TextChoices):
        NO_HABILITADA = "NO_HABILITADA", "No habilitada"
        PENDIENTE = "PENDIENTE", "Pendiente"
        CONFIRMADA = "CONFIRMADA", "Confirmada"
        CANCELADA = "CANCELADA", "Cancelada"

    solicitante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="solicitudes",
        verbose_name="solicitante",
    )
    area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name="solicitudes",
        verbose_name="unidad académica",
    )
    motivo = models.CharField(
        max_length=300,
        verbose_name="motivo de la solicitud",
    )
    observaciones = models.TextField(
        blank=True,
        verbose_name="observaciones y requerimientos técnicos",
    )
    # Una solicitud es de un solo día: sus bloques comparten esta fecha. Vivía
    # en cada SolicitudBloque, y nada impedía que dos bloques de la misma
    # solicitud tuvieran fechas distintas.
    fecha = models.DateField(verbose_name="fecha de la reserva")
    personas = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="cantidad de personas en sala",
    )
    sobre_tope_mensual = models.BooleanField("supera el tope mensual", default=False, editable=False)
    sobre_bloques_por_solicitud = models.BooleanField(
        "supera el máximo de bloques por solicitud", default=False, editable=False,
    )
    estado_validacion = models.CharField(
        max_length=20,
        choices=EstadoValidacion.choices,
        default=EstadoValidacion.PENDIENTE,
        verbose_name="estado de validación",
    )
    estado_confirmacion = models.CharField(
        max_length=20,
        choices=EstadoConfirmacion.choices,
        default=EstadoConfirmacion.NO_HABILITADA,
        verbose_name="estado de confirmación",
    )
    # US-03 AC1: cuándo salió el recordatorio. Lo escribe solo la tarea, junto
    # con el paso a PENDIENTE; responde un reclamo de "nunca me avisaron".
    recordatorio_enviado_en = models.DateTimeField(null=True, blank=True, verbose_name="recordatorio enviado el")
    # US-03 AC6: cuándo la canceló quien la pidió. Decide si la cancelación
    # cuenta como inasistencia (ver cancelar_cuenta_inasistencia).
    cancelada_en = models.DateTimeField(null=True, blank=True, verbose_name="cancelada el")
    # US-07 AC5: quién resolvió, cuándo y por qué. Los escribe solo
    # services.resolver; en /admin/ son de solo lectura.
    motivo_resolucion = models.TextField(blank=True, verbose_name="motivo de la resolución")
    resuelta_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name="resuelta por",
    )
    resuelta_en = models.DateTimeField(null=True, blank=True, verbose_name="resuelta el")
    # Cuando perdió un tope: la solicitud que se quedó con el bloque.
    asignada_a = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name="asignada a",
    )

    bloques = models.ManyToManyField(
        "agenda.Bloque",
        through="SolicitudBloque",
        related_name="solicitudes",
        verbose_name="bloques solicitados",
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="fecha de creación")
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name="última actualización")

    objects = SolicitudQuerySet.as_manager()

    class Meta:
        verbose_name = "solicitud de reserva"
        verbose_name_plural = "solicitudes de reserva"
        ordering = ["-creado_en"]

    def __str__(self):
        return f"Solicitud #{self.pk} - {self.solicitante} (Val: {self.get_estado_validacion_display()} / Conf: {self.get_estado_confirmacion_display()})"

    @property
    def total_personas(self):
        """Total de personas en sala: solicitante (1) + acompañantes registrados."""
        if self.pk:
            return 1 + self.acompanantes.count()
        return 1

    # Etiqueta de cada estado general; la clave sirve de clase CSS en las vistas.
    ESTADOS_GENERALES = {
        "revision": "En revisión por la Oficina",
        "retirada": "Retirada",
        "rechazada": "Rechazada",
        "confirmada": "Confirmada",
        "cancelada": "Cancelada",
        "por-confirmar": "Pendiente de confirmación",
        "no-confirmada": "No confirmada (inasistencia)",
        "ausente": "Ausente (inasistencia)",
        "aceptada": "Aceptada",
    }

    @property
    def estado_clave(self):
        """Clave del estado general, combinando validación y confirmación."""
        if self.estado_validacion == self.EstadoValidacion.PENDIENTE:
            return "revision"
        if self.estado_validacion == self.EstadoValidacion.RETIRADA:
            return "retirada"
        if self.estado_validacion == self.EstadoValidacion.RECHAZADA:
            return "rechazada"
        if self.estado_confirmacion == self.EstadoConfirmacion.CONFIRMADA:
            # US-15 AC6: faltar a un solo bloque de varios no es inasistencia.
            bloques = self.solicitudes_bloques.all()
            return "ausente" if bloques and all(sb.ausente for sb in bloques) else "confirmada"
        if self.estado_confirmacion == self.EstadoConfirmacion.CANCELADA:
            return "cancelada"
        # US-03: llegó su día sin confirmar. Se calcula, nadie cambia la fila:
        # el bloque ya no se espera y queda como inasistencia.
        if self.fecha <= timezone.localdate():
            return "no-confirmada"
        if self.estado_confirmacion == self.EstadoConfirmacion.PENDIENTE:
            return "por-confirmar"
        return "aceptada"

    @property
    def puede_retirarse(self):
        """Solo mientras la Oficina no la haya revisado (ver services.retirar_solicitud)."""
        return self.estado_validacion == self.EstadoValidacion.PENDIENTE

    @property
    def puede_confirmarse(self):
        """US-03: aceptada, sin confirmar ni cancelar, y a más tardar el día
        anterior (ver services.confirmar_solicitud)."""
        return (
            self.estado_validacion == self.EstadoValidacion.ACEPTADA
            and self.estado_confirmacion in (self.EstadoConfirmacion.NO_HABILITADA, self.EstadoConfirmacion.PENDIENTE)
            and self.fecha > timezone.localdate()
        )

    @property
    def confirmar_hasta(self):
        """US-03: el último día para confirmar, el anterior a la reserva."""
        return self.fecha - timedelta(days=1)

    @property
    def inicio(self):
        """Cuándo empieza su primer bloque, con fecha y zona horaria."""
        primero = min((sb.bloque.inicio for sb in self.solicitudes_bloques.all()), default=time.min)
        return timezone.make_aware(datetime.combine(self.fecha, primero))

    @property
    def puede_cancelarse(self):
        """US-03 AC6: aceptada, confirmada o no, hasta que empieza su primer
        bloque (ver services.cancelar_solicitud)."""
        return (
            self.estado_validacion == self.EstadoValidacion.ACEPTADA
            and self.estado_confirmacion != self.EstadoConfirmacion.CANCELADA
            and timezone.now() < self.inicio
        )

    @property
    def lunes(self):
        """El lunes de la semana de la reserva: desde ahí su horario está comprometido."""
        return self.fecha - timedelta(days=self.fecha.weekday())

    @property
    def cancelar_cuenta_inasistencia(self):
        """US-03 AC6: desde el lunes de la semana de la reserva, cancelar cuenta
        como inasistencia; antes, no, confirmada o no. Sin cancelar, responde
        por cancelar ahora; cancelada, por cuándo se canceló (sin esa fecha, no
        cuenta)."""
        cancelada = self.estado_confirmacion == self.EstadoConfirmacion.CANCELADA
        cuando = self.cancelada_en if cancelada else timezone.now()
        return cuando is not None and cuando >= timezone.make_aware(datetime.combine(self.lunes, time.min))

    @property
    def estado_general(self):
        """Síntesis de alto nivel del estado de la solicitud para vistas."""
        return self.ESTADOS_GENERALES[self.estado_clave]

    def clean(self):
        super().clean()
        # Solo al crearla: una solicitud ya registrada puede quedar en el pasado.
        if not self.pk and self.fecha:
            fecha_minima = primera_fecha_pedible()
            if self.fecha < fecha_minima:
                raise ValidationError({
                    "fecha": (
                        f"No se puede solicitar una reserva para el {self.fecha}. "
                        f"Las reservas deben realizarse a partir del lunes {fecha_minima.strftime('%d/%m/%Y')}."
                    )
                })

        total = self.total_personas
        MinValueValidator(1)(total)
        MaxValueValidator(5)(total)

        if self.estado_validacion != self.EstadoValidacion.ACEPTADA:
            if self.estado_confirmacion == self.EstadoConfirmacion.CONFIRMADA:
                raise ValidationError({
                    "estado_confirmacion": "No se puede confirmar una solicitud que no ha sido aceptada por el validador."
                })
            if self.estado_confirmacion == self.EstadoConfirmacion.PENDIENTE:
                raise ValidationError({
                    "estado_confirmacion": "La confirmación solo puede estar pendiente si la solicitud fue aceptada por el validador."
                })
            # Cancelar es parte del flujo de confirmación. Solo se
            # cancela si la solicitud fue previamente aceptada.
            if self.estado_confirmacion == self.EstadoConfirmacion.CANCELADA:
                raise ValidationError({
                    "estado_confirmacion": "Solo se puede cancelar una solicitud aceptada por el validador."
                })


class SolicitudBloque(models.Model):
    """Tabla intermedia explícita entre Solicitud de reserva y Bloque semanal.

    La fecha es la de la solicitud: el bloque de agenda es una plantilla
    semanal, y la solicitud dice qué día se usa.
    """

    solicitud = models.ForeignKey(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="solicitudes_bloques",
        verbose_name="solicitud",
    )
    bloque = models.ForeignKey(
        "agenda.Bloque",
        on_delete=models.PROTECT,
        related_name="solicitudes_bloques",
        verbose_name="bloque",
    )

    class Meta:
        verbose_name = "bloque de solicitud"
        verbose_name_plural = "bloques de solicitudes"
        constraints = [
            models.UniqueConstraint(
                fields=["solicitud", "bloque"],
                name="solicitud_bloque_unico",
            )
        ]

    def __str__(self):
        return f"Solicitud #{self.solicitud_id} - Bloque #{self.bloque_id}"

    @property
    def ticket(self):
        return f"T-{self.id:02d}"

    @property
    def fecha(self):
        return self.solicitud.fecha

    @property
    def inicio(self):
        return self.bloque.inicio

    @property
    def termino(self):
        return self.bloque.termino

    @property
    def ausente(self):
        """US-15 AC6: su check-out dice que no asistió, y ya no se puede corregir."""
        reporte = getattr(self, "reporte_checkout", None)
        return reporte is not None and not reporte.asistio and reporte.cerrado

    def clean(self):
        super().clean()
        # El admin valida los bloques antes de guardar la solicitud: puede
        # venir sin id, pero ya trae su fecha.
        solicitud = getattr(self, "solicitud", None)
        if not self.pk and self.bloque_id and solicitud and solicitud.fecha:
            fecha = solicitud.fecha

            # Quitado, bloqueado o de otra fecha: lo mismo que mira el validador.
            razon = impedimento(self.bloque, fecha)
            if razon is not None:
                raise ValidationError({"bloque": razon})

            if not self.bloque.admite(solicitud.area_id):
                raise ValidationError({
                    "bloque": f"El bloque {self.inicio:%H:%M} - {self.termino:%H:%M} es solo para {self.bloque.solo_para}."
                })

            ocupados = SolicitudBloque.objects.filter(
                bloque_id=self.bloque_id,
                solicitud__fecha=fecha,
                solicitud__estado_validacion=Solicitud.EstadoValidacion.ACEPTADA,
                solicitud__estado_confirmacion__in=[
                    Solicitud.EstadoConfirmacion.NO_HABILITADA,
                    Solicitud.EstadoConfirmacion.PENDIENTE,
                    Solicitud.EstadoConfirmacion.CONFIRMADA,
                ],
            )
            if self.solicitud_id:
                ocupados = ocupados.exclude(solicitud_id=self.solicitud_id)

            if ocupados.exists():
                raise ValidationError({
                    "bloque": f"El bloque {self.inicio:%H:%M} - {self.termino:%H:%M} ya se encuentra reservado para la fecha {fecha:%d/%m/%Y}."
                })

            propias_pendientes = SolicitudBloque.objects.filter(
                bloque_id=self.bloque_id,
                solicitud__fecha=fecha,
                solicitud__solicitante_id=solicitud.solicitante_id,
                solicitud__estado_validacion=Solicitud.EstadoValidacion.PENDIENTE,
            ).exclude(solicitud__estado_confirmacion=Solicitud.EstadoConfirmacion.CANCELADA)
            if self.solicitud_id:
                propias_pendientes = propias_pendientes.exclude(solicitud_id=self.solicitud_id)

            if propias_pendientes.exists():
                raise ValidationError({
                    "bloque": f"Ya tienes una solicitud pendiente para el bloque {self.inicio:%H:%M} - {self.termino:%H:%M} en la fecha {fecha:%d/%m/%Y}."
                })

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Acompanante(models.Model):
    """Identificación de acompañantes en sala para la solicitud (US-02 AC6)."""

    solicitud = models.ForeignKey(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="acompanantes",
        verbose_name="solicitud",
    )
    nombre = models.CharField(max_length=120, verbose_name="nombre")
    correo = models.EmailField(verbose_name="correo electrónico")

    class Meta:
        verbose_name = "acompañante"
        verbose_name_plural = "acompañantes"

    def __str__(self):
        return f"{self.nombre} ({self.correo})"
