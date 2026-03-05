from .strategies import StripeStrategy, BinanceStrategy

class PaymentFactory:
    @staticmethod
    def get_strategy(provider_name):
        if provider_name == 'stripe':
            return StripeStrategy()
        elif provider_name == 'binance':
            return BinanceStrategy()
        else:
            raise ValueError("Қолдау көрсетілмейтін төлем әдісі")