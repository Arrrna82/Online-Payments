from decimal import Decimal

class CurrencyHelper:
    # 静态汇率：1 USDT = 506.00 KZT (简化处理)
    RATE_USD = Decimal("506.00")

    @staticmethod
    def kzt_to_usd(amount_kzt):
        """将坚戈转换为美元，保留2位小数"""
        if not amount_kzt:
            return 0
        # 强制转换为 Decimal 进行计算，防止 float 精度丢失
        amount = Decimal(str(amount_kzt))
        return (amount / CurrencyHelper.RATE_USD).quantize(Decimal("0.01"))

    @staticmethod
    def kzt_to_usdt(amount_kzt):
        """将坚戈转换为 USDT"""
        # 逻辑同上
        amount = Decimal(str(amount_kzt))
        return (amount / CurrencyHelper.RATE_USD).quantize(Decimal("0.01"))