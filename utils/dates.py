"""Manejo de fechas en formato ISO (YYYY-MM-DD) y formatos en español."""

from datetime import date, datetime, timedelta

MESES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)
DIAS_SEMANA = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")


def hoy() -> date:
    return date.today()


def a_texto(fecha: date) -> str:
    return fecha.isoformat()


def desde_texto(texto: str) -> date:
    return date.fromisoformat((texto or "").strip()[:10])


def sumar_dias_inclusivo(fecha: date, dias: int) -> date:
    """Suma `dias` contando el día de inicio como el primero."""
    return fecha + timedelta(days=dias - 1)


def formatear_fecha(fecha_texto: str) -> str:
    if not fecha_texto:
        return "-"
    return desde_texto(fecha_texto).strftime("%d/%m/%Y")


def formatear_fecha_hora(fecha_hora_texto: str) -> str:
    if not fecha_hora_texto:
        return "-"
    return datetime.fromisoformat(fecha_hora_texto).strftime("%d/%m/%Y %H:%M")
