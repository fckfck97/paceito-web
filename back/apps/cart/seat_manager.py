from __future__ import annotations

from datetime import datetime, date
from typing import Iterable, List, Set, Tuple, Dict

from django.utils import timezone
from django.utils.dateparse import parse_date

from apps.orders.models import Order, OrderItem
from .models import CartItem

ACTIVE_ORDER_STATUSES = [
    Order.OrderStatus.pending,
    Order.OrderStatus.in_progress,
    Order.OrderStatus.completed,
]


def seat_capacity(product) -> int:
    try:
        stock = int(getattr(product, "stock", 0) or 0)
    except (TypeError, ValueError):
        stock = 0
    return stock if stock > 0 else 30


def normalize_departure(
    date_str: str | None, time_str: str | None
) -> Tuple[date, str]:
    date_obj = parse_date(date_str or "")
    if not date_obj:
        raise ValueError("Debes seleccionar una fecha para la salida.")

    time_value = (time_str or "").strip()
    if not time_value:
        raise ValueError("Debes seleccionar un horario para la salida.")

    try:
        datetime.strptime(time_value, "%H:%M")
    except ValueError as exc:
        raise ValueError("El horario seleccionado no es válido.") from exc

    return (date_obj, time_value)


def normalize_seat_numbers(raw: Iterable, capacity: int) -> List[str]:
    if raw is None:
        raise ValueError("Debes seleccionar al menos un puesto.")

    normalized: List[str] = []
    for value in raw:
        if value is None:
            continue
        label = str(value).strip().upper()
        if not label:
            continue
        try:
            numeric = int(label)
        except ValueError:
            raise ValueError(f"El puesto {label} no es válido.")
        if numeric < 1 or numeric > capacity:
            raise ValueError(f"El puesto {label} no existe en este bus.")
        normalized.append(str(numeric))

    if not normalized:
        raise ValueError("Debes seleccionar al menos un puesto.")

    unique = list(dict.fromkeys(normalized))
    return unique


def _flatten_passenger_payload(raw) -> Dict[str, str]:
    if raw is None:
        return {}
    flattened: Dict[str, str] = {}
    if isinstance(raw, dict):
        iterator = raw.items()
    elif isinstance(raw, list):
        iterator = []
        for entry in raw:
            if isinstance(entry, dict):
                seat = (
                    entry.get("seat")
                    or entry.get("seat_number")
                    or entry.get("puesto")
                    or entry.get("id")
                )
                name = (
                    entry.get("name")
                    or entry.get("passenger")
                    or entry.get("value")
                    or entry.get("label")
                )
                iterator.append((seat, name))
            elif isinstance(entry, (tuple, list)) and len(entry) >= 2:
                iterator.append((entry[0], entry[1]))
            else:
                continue
    else:
        return {}

    for seat_raw, name_raw in iterator:
        if seat_raw is None:
            continue
        seat_label = str(seat_raw).strip()
        if not seat_label:
            continue
        name_value = "" if name_raw is None else str(name_raw).strip()
        flattened[seat_label] = name_value
    return flattened


def normalize_passenger_names(seats: List[str], raw) -> Dict[str, str]:
    if not seats:
        return {}
    flattened = _flatten_passenger_payload(raw)
    if not flattened:
        raise ValueError("Debes ingresar el nombre del pasajero para cada puesto.")

    normalized: Dict[str, str] = {}
    for seat in seats:
        name = flattened.get(seat) or flattened.get(seat.lstrip("0"))
        if not name:
            raise ValueError(f"Debes ingresar el nombre para el puesto {seat}.")
        normalized[seat] = name
    return normalized


def taken_seats(
    *,
    product,
    departure_date: date,
    departure_time: str,
    exclude_cart_item: CartItem | None = None,
) -> Set[str]:
    blocked: Set[str] = set()
    now = timezone.now()

    cart_qs = CartItem.objects.filter(
        product=product,
        departure_date=departure_date,
        departure_time=departure_time,
        reserved_until__gt=now,
    )
    if exclude_cart_item:
        cart_qs = cart_qs.exclude(pk=exclude_cart_item.pk)
    for item in cart_qs:
        for seat in item.seat_numbers or []:
            blocked.add(str(seat))

    order_qs = OrderItem.objects.filter(
        product=product,
        departure_date=departure_date,
        departure_time=departure_time,
        order__status__in=ACTIVE_ORDER_STATUSES,
    )
    for item in order_qs:
        for seat in item.seat_numbers or []:
            blocked.add(str(seat))

    return blocked
