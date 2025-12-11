from rest_framework.response import Response
from rest_framework import permissions
from .serializers import (
    UserSerializerEdit,
    OTPRequestSerializer,
    OTPVerifySerializer,
    ExpoPushTokenUpsertSerializer,
    UserProfileSerializer,
    PublicProfileSerializer,
)
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import status
from .utils.jwt import build_tokens
from .models import (
    UserAccount as User,
    ExpoPushToken,
    UserProfile,
    Notification,
    build_default_username,
)
from rest_framework.views import APIView 
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .utils.sendOTP import send_sms_in_background
from django.db import transaction
from .utils.password import strong_random_password
from .utils.phone import normalize
import jwt, requests  # pyjwt para Apple
from google.oauth2 import id_token as google_id_token
from google.auth.transport import requests as google_requests 
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import ValidationError, NotFound, PermissionDenied
from apps.product.models import Product
from apps.product.serializers import ProductMinimalSerializer
from apps.utils.pagination import MediumSetPagination
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import LoginLog
from .utils.push import send_push
from rest_framework.permissions import IsAuthenticated
from django.http import Http404
def normalize_email(email: str) -> str:
    return email.strip().lower()


def resolve_user_identifier(identifier):
    """Resuelve usuario solo por UUID"""
    if not identifier:
        return None
    try:
        return User.objects.get(pk=identifier)
    except Exception:
        return None
  

class SocialLoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        provider = request.data.get("provider")
        raw_token = request.data.get("id_token")
        first_name = request.data.get("first_name")
        last_name = request.data.get("last_name")

        if not provider or not raw_token:
            return Response({"detail": "Faltan parámetros"}, status=400)

        if provider == "google":
            try:
                payload = google_id_token.verify_oauth2_token(
                    raw_token,
                    google_requests.Request(),          # sin audience fija
                )
                if payload["aud"] not in settings.GOOGLE_CLIENT_IDS:
                    return Response({"detail": "audience no permitido"}, status=400)
            except ValueError:
                return Response({"detail": "Token Google inválido"}, status=400)

            email       = payload["email"]
            first_name  = payload.get("given_name", "")
            last_name   = payload.get("family_name", "")

        elif provider == "apple":
            # Descarga las claves públicas de Apple (cachea 24 h)
            jwks = requests.get("https://appleid.apple.com/auth/keys").json()   # :contentReference[oaicite:1]{index=1}
            header = jwt.get_unverified_header(raw_token)
            key = next((k for k in jwks["keys"] if k["kid"] == header["kid"]), None)
            if not key:
                return Response({"detail": "Clave Apple no encontrada"}, status=400)

            public_key = jwt.algorithms.RSAAlgorithm.from_jwk(key)
            try:
                payload = jwt.decode(
                    raw_token,
                    public_key,
                    algorithms=["RS256"],
                    audience=settings.APPLE_ALLOWED_AUDS,
                    issuer="https://appleid.apple.com",
                )
            except jwt.PyJWTError:
                return Response({"detail": "Token Apple inválido"}, status=400)

            email       = payload.get("email")
            first_name  = first_name
            last_name   = last_name

        else:
            return Response({"detail": "Proveedor no soportado"}, status=400)

        # Crear / actualizar usuario
        user, _ = User.objects.get_or_create(
            email=email,
            defaults={
                "first_name": first_name,
                "last_name":  last_name,
                "password":   strong_random_password(),
            },
        )
        return Response(build_tokens(user), status=200)
      
class UserEditView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializerEdit(user, context={'request': request})
        return Response(serializer.data)

    def put(self, request):
        user = request.user
        serializer = UserSerializerEdit(user, data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


class ProfilePictureUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "Archivo 'file' requerido."}, status=status.HTTP_400_BAD_REQUEST)

        profile = getattr(request.user, "social_profile", None)
        if profile is None:
            profile = UserProfile.objects.create(
                user=request.user,
                username=build_default_username(request.user),
            )

        profile.avatar = upload
        profile.save(update_fields=["avatar"])

        avatar_url = None
        if profile.avatar:
            avatar_url = profile.avatar.url
            if hasattr(request, "build_absolute_uri"):
                avatar_url = request.build_absolute_uri(avatar_url)

        return Response({"avatar_url": avatar_url}, status=status.HTTP_200_OK)
      
   
class OTPLoginRequestView(APIView):
  """
  POST /auth/login/otp/request/
    { "email": "..."}  ó  { "phone": "3001234567", "channel": "sms|whatsapp" }
  Crea usuario si no existe y envía OTP.
  """
  permission_classes = [permissions.AllowAny]

  @transaction.atomic
  def post(self, request):
    print(request.data)
    ser = OTPRequestSerializer(data=request.data)
    ser.is_valid(raise_exception=True)

    email   = ser.validated_data.get("email")
    phone   = ser.validated_data.get("phone")

    user = None
    created = False

    if email:
      email_norm = normalize_email(email)
      
      # Check for demo account
      if email_norm == "apple.revisor@paceito.com" or email_norm == "google.revisor@paceito.com":
        user = User.objects.filter(email=email_norm).first()
        if user:
          return Response(build_tokens(user), status=200)
      
      user, created = User.objects.get_or_create(
        email=email_norm,
        defaults={
          "password": strong_random_password(),
          "first_name": "",
          "last_name": "",
        },
      )
    else:
      phone_norm = normalize(phone)
      user = User.objects.filter(phone=phone_norm).first()
      if not user:
        pseudo_email = f"{phone_norm}@paceito.com"
        user = User.objects.create_user(
          email=pseudo_email,
          password=strong_random_password(),
          phone=phone_norm,
          first_name="",
          last_name="",
        )
        created = True

    if created:
      user.rol = "client"
      user.save(update_fields=["rol"])

    # OTP
    otp = user.generate_otp()

    if email:
      send_mail(
        "Código de acceso a Paceito",
        f"Tu código es: {otp}",
        settings.DEFAULT_FROM_EMAIL,
        [email],
      )
    else:
      send_sms_in_background(
        f"+{normalize(phone)}",
        f"Tu código de acceso a Paceito es: {otp}",
      )

    return Response({"detail": "OTP enviado.", "is_new_user": created}, status=200)

class OTPLoginVerifyView(APIView):
  """
  POST /auth/login/otp/verify/
    { "identifier": "correo@dominio.com" ó "+573001234567", "otp": "12345678" }
  """
  permission_classes = [permissions.AllowAny]

  def post(self, request):
    ser = OTPVerifySerializer(data=request.data)
    ser.is_valid(raise_exception=True)

    ident = ser.validated_data["identifier"]
    otp   = ser.validated_data["otp"]
    
    # localizar usuario
    if "@" in ident:                             # es un correo
      email_norm = normalize_email(ident)
      user = User.objects.filter(email__iexact=email_norm).first()
    else:                                        # es teléfono
      user = User.objects.filter(phone=normalize(ident)).first()

    if not user:
      print("No se encontró el usuario.")
      return Response({"detail": "Usuario no encontrado."}, status=404)

    # Check for demo account - skip OTP verification
    if hasattr(user, 'email') and user.email == "apple.revisor@paceito.com" or user.email ==  "google.revisor@paceito.com":
      return Response(build_tokens(user), status=200)

    if user.otp != otp:
      return Response({"detail": "OTP inválido."}, status=400)
      
    # invalidar OTP y marcar verificado
    user.otp = None
    if not user.phone_verified and user.phone:
      user.phone_verified = True
    user.save(update_fields=["otp", "phone_verified"])

    return Response(build_tokens(user), status=200)



class OTPLoginRequestWebView(APIView):
    """
    POST /auth/login/otp/request/
      { "email": "usuario@dominio.com" }
    Envia OTP solo si el usuario existe y está activo.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = OTPRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        email_norm = normalize_email(ser.validated_data["email"])
        user = User.objects.filter(email=email_norm, is_active=True).first()

        if not user:
            return Response(
                {"detail": "Correo no autorizado."},
                status=403,
            )

        # Generar y enviar OTP
        otp = user.generate_otp("web")
        send_mail(
            "Código de acceso",
            f"Tu código es: {otp}",
            settings.DEFAULT_FROM_EMAIL,
            [email_norm],
        )

        return Response({"detail": "OTP enviado."}, status=200)
      
      

class ExpoPushTokenView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        print(f"🔍 ExpoPushToken request.data: {request.data}")
        print(f"🔍 request.user: {request.user}, is_authenticated: {getattr(request.user, 'is_authenticated', None)}")

        ser = ExpoPushTokenUpsertSerializer(data=request.data)
        try:
            ser.is_valid(raise_exception=True)
        except ValidationError:
            print("❌ Serializer errors:", ser.errors)
            return Response({"detail": ser.errors}, status=400)

        token = ser.validated_data["token"]
        device_os = ser.validated_data["device_os"]
        user = request.user if getattr(request.user, "is_authenticated", False) else None

        # Si no viene autenticado, intentamos user_id (opcional)
        if user is None:
            user_id = ser.validated_data.get("user_id")
            print(f"🔍 user_id extraído del serializer: {user_id}")
            if user_id:
                try:
                    user = User.objects.get(pk=user_id)
                    print(f"✅ Usuario encontrado por user_id: {user.id} - {user.email}")
                except User.DoesNotExist:
                    print(f"❌ Usuario con ID {user_id} no encontrado")
                    user = None

        # === Upsert por token ===
        try:
            token_obj = ExpoPushToken.objects.get(token=token)
            # Actualizamos campos
            token_obj.device_os = device_os
            token_obj.active = True

            # Reasignar usuario si procede:
            # - Si antes no tenía usuario y ahora sí → asigna
            # - Si tenía otro usuario y ahora viene uno distinto → reasigna (token pudo “migrar”)
            if user and (token_obj.user_id != getattr(user, "id", None)):
                token_obj.user = user

            token_obj.save(update_fields=["device_os", "active", "user", "last_used"])
            action = "actualizado"
        except ExpoPushToken.DoesNotExist:
            token_obj = ExpoPushToken.objects.create(
                token=token,
                device_os=device_os,
                active=True,
                user=user if user else None,
            )
            action = "creado"

        user_info = f"usuario {token_obj.user_id} ({token_obj.user.email})" if token_obj.user_id else "sin usuario"
        print(f"✅ Push token {action} para {user_info}")

        return Response({"detail": "Token de push actualizado."}, status=200)

class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        limit_param = request.query_params.get("limit")
        try:
            limit = int(limit_param) if limit_param is not None else 50
        except (TypeError, ValueError):
            limit = 50
        limit = max(1, min(limit, 100))

        notifications_qs = request.user.notifications.order_by("-created_at")[:limit]
        payload = [
            {
                "id": notif.id,
                "title": notif.title,
                "body": notif.body,
                "data": notif.data or {},
                "created_at": notif.created_at.isoformat(),
                "read": notif.read,
            }
            for notif in notifications_qs
        ]
        return Response({"results": payload})


class NotificationMarkReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, notification_id):
        notif = get_object_or_404(
            Notification, pk=notification_id, user=request.user
        )
        if not notif.read:
            notif.read = True
            notif.save(update_fields=["read"])
        return Response({"read": True})


class NotificationMarkAllView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        request.user.notifications.filter(read=False).update(read=True)
        return Response({"marked": True})


class NotificationDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, notification_id):
        notif = get_object_or_404(
            Notification, pk=notification_id, user=request.user
        )
        notif.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class AccountDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk, *args, **kwargs):
        if pk != request.user.pk:          # evita borrar cuentas ajenas
            raise Http404
        request.user.delete()
        return Response(status=204)