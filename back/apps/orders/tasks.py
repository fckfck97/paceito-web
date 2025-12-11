"""
Tareas para gestión de viajes y notificaciones
"""
import logging
from datetime import datetime, timedelta
from django.utils import timezone
from .models import Order
from apps.user.utils.push import send_push
from apps.user.models import Notification

logger = logging.getLogger(__name__)


def send_trip_reminders():
    """
    Envía notificaciones a los usuarios 15 minutos antes de que inicie su viaje.
    Esta función debe ejecutarse cada minuto mediante un cron job o celery beat.
    """
    now = timezone.now()
    # Buscar viajes que inicien en 15 minutos (±1 minuto de margen)
    start_time = now + timedelta(minutes=14)
    end_time = now + timedelta(minutes=16)
    
    trips_to_notify = Order.objects.filter(
        status=Order.OrderStatus.pending,
        trip_start_time__gte=start_time,
        trip_start_time__lte=end_time,
        notification_sent=False
    ).select_related('user')
    
    for trip in trips_to_notify:
        try:
            # Crear notificación en base de datos
            Notification.objects.create(
                user=trip.user,
                title="¡Tu viaje está por comenzar! 🚌",
                body=f"Tu viaje hacia {trip.shipping_name} sale en 15 minutos. ¡Prepárate!",
                data={
                    "type": "trip_reminder",
                    "transaction_id": str(trip.transaction_id),
                    "order_id": str(trip.id),
                    "zone": trip.shipping_name,
                    "departure_time": trip.trip_start_time.isoformat() if trip.trip_start_time else None,
                },
            )
            
            # Enviar notificación push
            send_push(
                title="¡Tu viaje está por comenzar! 🚌",
                body=f"Tu viaje hacia {trip.shipping_name} sale en 15 minutos. ¡Prepárate!",
                data={
                    "type": "trip_reminder",
                    "transaction_id": str(trip.transaction_id),
                    "order_id": str(trip.id),
                    "zone": trip.shipping_name,
                },
                user=trip.user,
            )
            
            # Marcar como notificado
            trip.notification_sent = True
            trip.save(update_fields=['notification_sent'])
            
            logger.info(f"Notificación de viaje enviada: {trip.transaction_id}")
            
        except Exception as e:
            logger.error(f"Error enviando notificación para viaje {trip.transaction_id}: {e}")
    
    return len(trips_to_notify)


def check_and_start_trips():
    """
    Verifica y actualiza automáticamente los viajes que deberían estar en progreso.
    Esta función debe ejecutarse cada minuto.
    """
    now = timezone.now()
    
    # Buscar viajes pendientes cuya hora de inicio ya pasó
    trips_to_start = Order.objects.filter(
        status=Order.OrderStatus.pending,
        trip_start_time__lte=now
    )
    
    for trip in trips_to_start:
        try:
            trip.status = Order.OrderStatus.in_progress
            trip.save(update_fields=['status', 'updated_at'])
            
            # Enviar notificación de inicio
            Notification.objects.create(
                user=trip.user,
                title="¡Tu viaje ha iniciado! 🚦",
                body=f"El viaje hacia {trip.shipping_name} ha comenzado. ¡Buen viaje!",
                data={
                    "type": "trip_started",
                    "transaction_id": str(trip.transaction_id),
                    "order_id": str(trip.id),
                },
            )
            
            send_push(
                title="¡Tu viaje ha iniciado! 🚦",
                body=f"El viaje hacia {trip.shipping_name} ha comenzado. ¡Buen viaje!",
                data={
                    "type": "trip_started",
                    "transaction_id": str(trip.transaction_id),
                },
                user=trip.user,
            )
            
            logger.info(f"Viaje iniciado automáticamente: {trip.transaction_id}")
            
        except Exception as e:
            logger.error(f"Error iniciando viaje {trip.transaction_id}: {e}")
    
    return len(trips_to_start)
