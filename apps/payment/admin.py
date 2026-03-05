from django.contrib import admin
from .models import Merchant, Order, PaymentTransaction

@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ('name', 'api_key', 'created_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_sn', 'merchant', 'amount_kzt', 'status', 'created_at')
    list_filter = ('status', 'merchant')
    search_fields = ('order_sn',)

@admin.register(PaymentTransaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('order', 'provider', 'amount_converted', 'currency', 'created_at')
    list_filter = ('provider', 'currency')