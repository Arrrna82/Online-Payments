from django.db import models
from django.utils import timezone
from .utils.currency import CurrencyHelper

class Merchant(models.Model):
    name = models.CharField("Саудагердің аты", max_length=100)
    api_key = models.CharField("API Key", max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Төленбеді'),
        ('paid', 'Төленді'),
        ('failed', 'Төлем орындалмады'),
    ]

    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, verbose_name="所属商户")
    order_sn = models.CharField("Сатушының тапсырыс нөмірі", max_length=100, unique=True)
    amount_kzt = models.DecimalField("Сома(KZT)", max_digits=12, decimal_places=2)
    description = models.CharField("Өнім сипаттамасы", max_length=255, default="Тауарларды төлеу")
    status = models.CharField("күйі", max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField("төлеу уақыты", null=True, blank=True)

    def mark_as_paid(self):
        if self.status != 'paid':
            self.status = 'paid'
            self.paid_at = timezone.now()
            self.save()

    def __str__(self):
        return f"{self.order_sn} - {self.amount_kzt} KZT"

class PaymentTransaction(models.Model):
    PROVIDER_CHOICES = [
        ('stripe', 'Stripe'),
        ('binance', 'Binance Pay'),
    ]

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='transactions')
    provider = models.CharField("төлем тәсілі", max_length=20, choices=PROVIDER_CHOICES)
    external_id = models.CharField("Үшінші тараптың сериялық нөмірі", max_length=255, blank=True)
    amount_converted = models.DecimalField("Нақты төленген сома (шетел валютасы)", max_digits=12, decimal_places=2)
    currency = models.CharField("Валюта", max_length=10)
    raw_response = models.JSONField("өңделмеген жауап деректері", default=dict)
    created_at = models.DateTimeField(auto_now_add=True)