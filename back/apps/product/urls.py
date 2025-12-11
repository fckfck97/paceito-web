from django.urls import path
from .views import (
    ProductAPIView,
    ProductListAPIView,
    RouteStopAPIView,
    RouteLiveLocationAPIView,
    RouteSeatMapAPIView,
)

urlpatterns = [
    path('', ProductAPIView.as_view(), name='product-list'),
    path('created/', ProductAPIView.as_view(), name='product-created'),

    path('<int:pk>/', ProductAPIView.as_view(), name='product-detail'),
    path('<uuid:pk>/update/', ProductAPIView.as_view(), name='product-update'),
    
    path('<uuid:product_id>/stops/', RouteStopAPIView.as_view(), name='route-stops'),
    path('<uuid:product_id>/stops/<uuid:stop_id>/', RouteStopAPIView.as_view(), name='route-stop-detail'),
    path('<uuid:product_id>/live-location/', RouteLiveLocationAPIView.as_view(), name='route-live-location'),
    path('<uuid:product_id>/seat-map/', RouteSeatMapAPIView.as_view(), name='route-seat-map'),

    path('list/', ProductListAPIView.as_view(), name='product-list-all'),
 
]
