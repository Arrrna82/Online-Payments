from . import views
from django.shortcuts import redirect
from django.contrib import admin
from django.urls import path, include
urlpatterns = [
    path('', lambda request: redirect('checkout', order_id=1), name='home'),
    path('checkout/<int:order_id>/', views.checkout_view, name='checkout'),
    path('success/', views.success_view, name='success'), # <--- 新增
    path('failed/', views.failed_view, name='failed'),    # <--- 新增
    path('webhook/stripe/', views.stripe_webhook, name='stripe_webhook'),
    path('webhook/binance/', views.binance_webhook, name='binance_webhook'),
    path('mock-binance/<int:order_id>/', views.mock_binance_view, name='mock_binance'),
]