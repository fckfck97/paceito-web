from djoser.serializers import UserCreateSerializer
from rest_framework import serializers

from .models import UserAccount as User, LoginLog, UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    cover_url = serializers.SerializerMethodField()
    posts_count = serializers.SerializerMethodField()
    class Meta:
        model = UserProfile
        fields = (
            'bio',
            'avatar_url',
            'cover_url',
            'posts_count',
        )
        extra_kwargs = {
            'bio': {'required': False, 'allow_blank': True},
        }

    def _build_absolute_uri(self, file_field):
        if not file_field:
            return None
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(file_field.url)
        return file_field.url

    def get_avatar_url(self, obj):
        return self._build_absolute_uri(obj.avatar)

    def get_cover_url(self, obj):
        return self._build_absolute_uri(obj.cover_image)

    def get_posts_count(self, obj):
        return obj.user.products.count() if obj.user_id else 0

class UserCreateSerializer(UserCreateSerializer):

    class Meta(UserCreateSerializer.Meta):
        model = User
        fields = (
           'email',
            'first_name',
            'last_name',
            'phone',
            'rol',
        )
        
class UserSerializerEdit(serializers.ModelSerializer):
    social_profile = UserProfileSerializer(required=False)

    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'first_name',
            'last_name',
            'phone',
            'rol',
            'social_profile',
        )

    def to_internal_value(self, data):
        """
        Sobrescribimos para pasar la instancia del perfil al serializer anidado.
        Esto permite que el serializer del perfil acceda a la instancia existente.
        """
        social_data = data.get('social_profile')
        
        if social_data and self.instance:
            # Obtener o crear el perfil antes de la validación
            profile = getattr(self.instance, 'social_profile', None)
            if profile:
                # Configurar la instancia en el field del serializer anidado
                self.fields['social_profile'].instance = profile
        
        return super().to_internal_value(data)

    def update(self, instance, validated_data):
        social_data = validated_data.pop('social_profile', None)
        user = super().update(instance, validated_data)

        if social_data is not None:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            
            if "bio" in social_data and social_data["bio"] is not None:
                profile.bio = social_data["bio"]

            profile.save()

        return user


class OTPRequestSerializer(serializers.Serializer):
    """
    Recibe e‑mail o teléfono para solicitar OTP.
    """
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)

    def validate(self, attrs):
        email = attrs.get("email")
        phone = attrs.get("phone")
        if not email and not phone:
            raise serializers.ValidationError("Debes enviar email o phone.")
        return attrs


class OTPVerifySerializer(serializers.Serializer):
    identifier = serializers.CharField()
    otp        = serializers.CharField()
    source     = serializers.ChoiceField(      # «web» o «app» (móvil)
        choices=('web', 'app'), default='app', required=False
    )

    def validate(self, data):
        expected_len = 6 if data['source'] == 'web' else 4
        otp = data['otp']

        if not otp.isdigit() or len(otp) != expected_len:
            raise serializers.ValidationError(
                {"otp": f"El código debe tener {expected_len} dígitos numéricos."}
            )
        return data
class LoginLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginLog
        fields = ('id', 'user', 'ip_address',
                  'user_agent', 'success', 'created_at')
        depth = 1               # incluye email / nombre del usuario

class ExpoPushTokenUpsertSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=255)
    device_os = serializers.ChoiceField(choices=["ios", "android"])
    user_id = serializers.UUIDField(required=False, allow_null=True)


class PublicProfileSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    email = serializers.EmailField()
    first_name = serializers.CharField(allow_blank=True)
    last_name = serializers.CharField(allow_blank=True)
    full_name = serializers.CharField(allow_blank=True)
    bio = serializers.CharField(allow_blank=True, required=False)
    avatar_url = serializers.CharField(allow_null=True)
    cover_url = serializers.CharField(allow_null=True)
    posts_count = serializers.IntegerField()
    products = serializers.ListField(child=serializers.DictField())



