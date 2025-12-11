from django.urls import path

from .views import CheckoutSummaryView, StripeIntentView, CheckoutCompleteView, PaymentSheetView

app_name = "payment"

urlpatterns = [

    # Nuevos endpoints de Stripe Checkout
    path('checkout/summary/', CheckoutSummaryView.as_view(), name='checkout_summary'),
    path('checkout/payment-sheet/', PaymentSheetView.as_view(), name='payment_sheet'),
    path('checkout/stripe-intent/', StripeIntentView.as_view(), name='stripe_intent'),
    path('checkout/complete/', CheckoutCompleteView.as_view(), name='checkout_complete'),
]