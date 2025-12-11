from django.urls import path
from .views import (
    SocialLoginView,
    UserEditView,
    ProfilePictureUploadView,
    OTPLoginRequestView,
    OTPLoginVerifyView,
    OTPLoginRequestWebView,
    ExpoPushTokenView,
    NotificationListView,
    NotificationDetailView,
    NotificationMarkReadView,
    NotificationMarkAllView,
    AccountDeleteView,
)

urlpatterns = [
    path("social/login/", SocialLoginView.as_view(), name="social_login"),
    path('edit/', UserEditView.as_view(), name='user_edit'),
    path("login/otp/request/", OTPLoginRequestView.as_view(),name="otp_login_request"),
    path("login/otp/verify/",  OTPLoginVerifyView.as_view(),name="otp_login_verify"),
    
    path("login/otp/request/web/", OTPLoginRequestWebView.as_view(),name="otp_login_request_web"),
    path('expo/push/token/', ExpoPushTokenView.as_view(), name='expo_push_token'),
    path('profile/picture/', ProfilePictureUploadView.as_view(), name='profile_picture_upload'),
    path('delete/account/<uuid:pk>/', AccountDeleteView.as_view(), name='account_delete'),
    # Social Profile endpoints
    path("notifications/", NotificationListView.as_view(), name="notifications-list"),
    path("notifications/mark-all-read/", NotificationMarkAllView.as_view(), name="notifications-mark-all"),
    path("notifications/<int:notification_id>/", NotificationDetailView.as_view(), name="notifications-detail"),
    path("notifications/<int:notification_id>/read/", NotificationMarkReadView.as_view(), name="notifications-read"),
]
