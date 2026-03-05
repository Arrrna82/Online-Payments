import json
import stripe
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Order, PaymentTransaction, Merchant
from .services.factory import PaymentFactory


# 1. 收银台页面
def checkout_view(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        provider = request.POST.get('provider')  # 'stripe' 或 'binance'

        try:
            # 策略模式调用
            strategy = PaymentFactory.get_strategy(provider)
            url, external_id, amount, currency = strategy.create_payment_link(order, request)

            # 记录流水
            PaymentTransaction.objects.create(
                order=order,
                provider=provider,
                external_id=external_id,
                amount_converted=amount,
                currency=currency
            )
            return redirect(url)
        except Exception as e:
            return render(request, 'failed.html', {'error': str(e)})

    return render(request, 'checkout.html', {'order': order})


# 2. Stripe Webhook
@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        # 通过 client_reference_id 找回订单
        order_id = session.get('client_reference_id')
        if order_id:
            order = Order.objects.get(id=order_id)
            order.mark_as_paid()

    return HttpResponse(status=200)


# 3. Binance Webhook (简化版)
@csrf_exempt
def binance_webhook(request):
    # 实际生产中必须验证 Header 签名！毕设演示可简化。
    try:
        data = json.loads(request.body)
        if data.get('bizStatus') == 'PAY_SUCCESS':
            # 从 data['data'] 解析 merchantTradeNo 等信息
            # 这里简化逻辑，假设直接信任
            pass
            # 实际上你需要根据 merchantTradeNo 解析出 order ID 并更新
    except:
        pass
    return HttpResponse("OK")

def success_view(request):
    return render(request, 'success.html')

def failed_view(request):
    return render(request, 'failed.html', {'error': '支付已取消或失败'})


def mock_binance_view(request, order_id):
    """模拟币安收银台"""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        # 模拟用户点击了“确认支付”
        order.mark_as_paid()  # 更新订单状态为已支付
        return redirect('success')  # 跳转回你的绿色成功页

    return render(request, 'mock_binance.html', {'order': order})