
import logging
from datetime import datetime, timedelta
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import (
    AccessLog, Person, TokenID, Zone, Group, 
    GroupHasAccessToZone
)

logger = logging.getLogger(__name__)


def get_client_ip(request):
    """Obtiene la IP real del cliente"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@csrf_exempt
@require_http_methods(["POST"])
def check_access(request):
    """
    Verifica si un token RFID tiene acceso a una zona específica.
    
    POST /api/check_access
    Body: {
        "card_id": "ABC123",
        "zone_id": 1
    }
    
    Responses:
        200: {"access": true, "person": {...}, "zone": {...}}
        200: {"access": false, "reason": "..."}
        400: {"error": "Missing parameters"}
        404: {"error": "Not found"}
    """
    
    # Validar método
    if request.method != "POST":
        return JsonResponse(
            {"error": "Only POST method is allowed"}, 
            status=405
        )
    
    # Obtener parámetros
    rfid_code = request.POST.get("card_id") or request.POST.get("rfid_code")
    zone_id = request.POST.get("zone_id")
    
    # Validar parámetros requeridos
    if not rfid_code or not zone_id:
        return JsonResponse(
            {
                "error": "Missing required parameters",
                "required": ["card_id", "zone_id"]
            }, 
            status=400
        )
    
    ip_address = get_client_ip(request)
    
    # Buscar token
    try:
        token = TokenID.objects.select_related("RUT").get(
            RFIDCode=rfid_code,
            is_token_enabled=True
        )
        person = token.RUT
    except TokenID.DoesNotExist:
        # Log de acceso denegado
        AccessLog.objects.create(
            rfid_code=rfid_code,
            zone_id=zone_id,
            result=AccessLog.AccessResult.DENIED_TOKEN,
            reason="Token no encontrado o deshabilitado",
            ip_address=ip_address
        )
        
        logger.warning(f"Access denied - Invalid token: {rfid_code} from IP {ip_address}")
        
        return JsonResponse(
            {
                "access": False,
                "reason": "Invalid or disabled token"
            },
            status=200  # 200 porque es una respuesta válida, no un error
        )
    
    # Verificar si la persona está expirada
    if person.is_expired:
        AccessLog.objects.create(
            rfid_code=rfid_code,
            zone_id=zone_id,
            person=person,
            result=AccessLog.AccessResult.DENIED_EXPIRED,
            reason="Persona con acceso expirado",
            ip_address=ip_address
        )
        
        return JsonResponse(
            {
                "access": False,
                "reason": "Person access expired",
                "person": {
                    "name": person.name,
                    "rut": person.RUT,
                    "expiration_date": person.expiration_date.isoformat() if person.expiration_date else None
                }
            },
            status=200
        )
    
    # Buscar zona
    try:
        zone = Zone.objects.get(id=zone_id)
    except Zone.DoesNotExist:
        AccessLog.objects.create(
            rfid_code=rfid_code,
            zone_id=zone_id,
            person=person,
            result=AccessLog.AccessResult.DENIED_ZONE,
            reason="Zona no encontrada",
            ip_address=ip_address
        )
        
        logger.error(f"Access check failed - Zone not found: {zone_id}")
        
        return JsonResponse(
            {
                "access": False,
                "reason": "Zone not found"
            },
            status=200
        )
    
    # Verificar permisos por grupos
    for group in person.groups.all():
        # Saltar grupos expirados
        if group.is_expired:
            continue
        
        # Verificar si el grupo tiene acceso a la zona
        has_access = GroupHasAccessToZone.objects.filter(
            group=group,
            zone=zone,
            is_active=True
        ).exists()
        
        if has_access:
            # Log de acceso concedido
            AccessLog.objects.create(
                rfid_code=rfid_code,
                zone=zone,
                person=person,
                result=AccessLog.AccessResult.GRANTED,
                reason=f"Acceso concedido por grupo: {group.name}",
                ip_address=ip_address
            )
            
            logger.info(f"Access granted - {person.name} ({person.RUT}) to {zone.name}")
            
            return JsonResponse({
                "access": True,
                "person": {
                    "name": person.name,
                    "rut": person.RUT,
                    "email": person.email
                },
                "zone": {
                    "id": zone.id,
                    "name": zone.name
                },
                "group": {
                    "name": group.name
                },
                "timestamp": timezone.now().isoformat()
            })
    
    # Si llegamos aquí, no tiene acceso
    AccessLog.objects.create(
        rfid_code=rfid_code,
        zone=zone,
        person=person,
        result=AccessLog.AccessResult.DENIED_PERMISSION,
        reason="Sin permisos activos para esta zona",
        ip_address=ip_address
    )
    
    logger.warning(f"Access denied - {person.name} ({person.RUT}) to {zone.name}")
    
    return JsonResponse({
        "access": False,
        "reason": "No active group with access to this zone",
        "person": {
            "name": person.name,
            "rut": person.RUT
        },
        "zone": {
            "name": zone.name
        }
    })


@api_view(['GET'])

#@permission_classes([IsAuthenticated])
def get_person_permissions(request, rut):
    """
    Obtiene todos los permisos de una persona por RUT.
    
    GET /api/person/{rut}/permissions
    
    Response:
        200: {
            "person": {...},
            "tokens": [...],
            "groups": [...],
            "zones": [...]
        }
    """
    try:
        person = Person.objects.get(RUT=rut)
    except Person.DoesNotExist:
        return Response(
            {"error": f"Person with RUT {rut} not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Obtener tokens
    tokens = TokenID.objects.filter(RUT=person)
    
    # Obtener grupos y zonas
    groups = person.groups.all()
    zones = Zone.objects.filter(
        grouphasaccesstozone__group__in=groups,
        grouphasaccesstozone__is_active=True
    ).distinct()
    
    return Response({
        "person": {
            "name": person.name,
            "rut": person.RUT,
            "email": person.email,
            "is_expired": person.is_expired,
            "expiration_date": person.expiration_date.isoformat() if person.expiration_date else None
        },
        "tokens": [
            {
                "id": token.id,
                "rfid_code": token.RFIDCode,
                "is_enabled": token.is_token_enabled
            }
            for token in tokens
        ],
        "groups": [
            {
                "id": group.id,
                "name": group.name,
                "is_expired": group.is_expired,
                "expiration_date": group.expiration_date.isoformat() if group.expiration_date else None
            }
            for group in groups
        ],
        "zones": [
            {
                "id": zone.id,
                "name": zone.name,
                "description": zone.description
            }
            for zone in zones
        ]
    })


@api_view(['GET'])
#@permission_classes([IsAuthenticated])
def get_access_logs(request):
    """
    Obtiene el historial de logs de acceso con filtros.
    
    GET /api/access-logs?person_rut=...&zone_id=...&result=...&from=...&to=...&limit=100
    
    Parámetros:
        - person_rut: Filtrar por RUT de persona
        - zone_id: Filtrar por ID de zona
        - result: Filtrar por resultado (granted, denied_token, etc.)
        - from: Fecha desde (ISO format)
        - to: Fecha hasta (ISO format)
        - limit: Máximo de registros (default: 100, max: 1000)
    """
    
    # Construir query
    logs = AccessLog.objects.select_related('person', 'zone').all()
    
    # Filtros
    person_rut = request.GET.get('person_rut')
    if person_rut:
        logs = logs.filter(person__RUT=person_rut)
    
    zone_id = request.GET.get('zone_id')
    if zone_id:
        logs = logs.filter(zone_id=zone_id)
    
    result = request.GET.get('result')
    if result:
        logs = logs.filter(result=result)
    
    # Filtro de fechas
    from_date = request.GET.get('from')
    if from_date:
        try:
            from_dt = datetime.fromisoformat(from_date)
            logs = logs.filter(timestamp__gte=from_dt)
        except ValueError:
            pass
    
    to_date = request.GET.get('to')
    if to_date:
        try:
            to_dt = datetime.fromisoformat(to_date)
            logs = logs.filter(timestamp__lte=to_dt)
        except ValueError:
            pass
    
    # Límite
    limit = int(request.GET.get('limit', 100))
    limit = min(limit, 1000)  # Máximo 1000
    
    logs = logs[:limit]
    
    return Response({
        "count": logs.count(),
        "limit": limit,
        "logs": [
            {
                "id": log.id,
                "rfid_code": log.rfid_code,
                "person": {
                    "name": log.person.name,
                    "rut": log.person.RUT
                } if log.person else None,
                "zone": {
                    "id": log.zone.id,
                    "name": log.zone.name
                } if log.zone else None,
                "result": log.result,
                "result_display": log.get_result_display(),
                "reason": log.reason,
                "ip_address": log.ip_address,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]
    })


@api_view(['GET'])
#@permission_classes([IsAuthenticated])
def get_access_stats(request):
    """
    Obtiene estadísticas de accesos.
    
    GET /api/access-stats?days=7
    
    Response:
        200: {
            "period": "last_7_days",
            "total_attempts": 1234,
            "granted": 1000,
            "denied": 234,
            "by_result": {...},
            "top_zones": [...],
            "top_users": [...]
        }
    """
    
    days = int(request.GET.get('days', 7))
    from_date = timezone.now() - timedelta(days=days)
    
    logs = AccessLog.objects.filter(timestamp__gte=from_date)
    
    # Estadísticas generales
    total = logs.count()
    granted = logs.filter(result=AccessLog.AccessResult.GRANTED).count()
    denied = total - granted
    
    # Por tipo de resultado
    by_result = logs.values('result').annotate(count=Count('id')).order_by('-count')
    
    # Zonas más accedidas
    top_zones = (
        logs.filter(zone__isnull=False)
        .values('zone__id', 'zone__name')
        .annotate(count=Count('id'))
        .order_by('-count')[:10]
    )
    
    # Usuarios más activos
    top_users = (
        logs.filter(person__isnull=False)
        .values('person__id', 'person__name', 'person__RUT')
        .annotate(count=Count('id'))
        .order_by('-count')[:10]
    )
    
    return Response({
        "period": f"last_{days}_days",
        "from_date": from_date.isoformat(),
        "to_date": timezone.now().isoformat(),
        "total_attempts": total,
        "granted": granted,
        "denied": denied,
        "success_rate": round((granted / total * 100) if total > 0 else 0, 2),
        "by_result": [
            {
                "result": item['result'],
                "count": item['count']
            }
            for item in by_result
        ],
        "top_zones": [
            {
                "zone_id": item['zone__id'],
                "zone_name": item['zone__name'],
                "access_count": item['count']
            }
            for item in top_zones
        ],
        "top_users": [
            {
                "person_id": item['person__id'],
                "name": item['person__name'],
                "rut": item['person__RUT'],
                "access_count": item['count']
            }
            for item in top_users
        ]
    })