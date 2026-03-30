from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('checkout/<int:order_id>/', views.checkout_payment, name='checkout_payment'),
    path('success/<str:order_number>/', views.payment_success, name='payment_success'),
    path('cancel/<str:order_number>/', views.payment_cancel, name='payment_cancel'),
    path('webhook/', views.stripe_webhook, name='stripe_webhook'),
]
