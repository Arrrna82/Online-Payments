import stripe
import uuid
import json
from django.urls import reverse
from abc import ABC, abstractmethod
from django.conf import settings
from binance.pay.merchant import Merchant as BinanceClient
from ..utils.currency import CurrencyHelper


# 抽象基类
class PaymentStrategy(ABC):
    @abstractmethod
    def create_payment_link(self, order, request):
        pass


# 1. Stripe 策略
class StripeStrategy(PaymentStrategy):
    def create_payment_link(self, order, request):
        stripe.api_key = settings.STRIPE_SECRET_KEY

        # 转换金额
        usd_amount = CurrencyHelper.kzt_to_usd(order.amount_kzt)

        # 创建 Checkout Session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': order.description},
                    'unit_amount': int(usd_amount * 100),  # 美元转美分
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri('/success/'),
            cancel_url=request.build_absolute_uri('/failed/'),
            client_reference_id=str(order.id),  # 关键：把订单ID传给Stripe
        )
        return session.url, session.id, usd_amount, 'USD'


# 2. 币安策略
class BinanceStrategy(PaymentStrategy):
    def create_payment_link(self, order, request):
        usdt_amount = CurrencyHelper.kzt_to_usdt(order.amount_kzt)
        trade_no = f"{order.order_sn}_{uuid.uuid4().hex[:6]}"  # 保证唯一性

        if settings.BINANCE_API_KEY == 'dummy_binance_api_key' or not settings.BINANCE_API_KEY:
            # 跳转到我们自己写的模拟币安页面
            mock_url = request.build_absolute_uri(reverse('mock_binance', args=[order.id]))
            return mock_url, f"MOCK_BIN_{trade_no}", usdt_amount, 'USDT'

        client = BinanceClient(key=settings.BINANCE_API_KEY, secret=settings.BINANCE_SECRET_KEY)
        payload = {
            "env": {"terminalType": "WEB"},
            "merchantTradeNo": trade_no,
            "orderAmount": float(usdt_amount),  # 币安库需要 float
            "currency": "USDT",
            "goods": {
                "goodsType": "01",
                "goodsCategory": "Z000",
                "goodsReferenceId": str(order.id),
                "goodsName": order.description,
            },
            "returnUrl": request.build_absolute_uri('/success/'),
            "cancelUrl": request.build_absolute_uri('/failed/')
        }

        response = client.new_order(payload)

        if response['status'] == 'SUCCESS':
            return response['data']['checkoutUrl'], response['data']['prepayId'], usdt_amount, 'USDT'
        else:
            raise Exception(f"Binance Error: {json.dumps(response)}")