class FundingStrategy:
    def __init__(self, min_spread=0.0001): 
        self.min_spread = min_spread

    def check_opportunity(self, rate_binance, rate_bybit):
            # Cálculo dos Spreads
            spread_inter = abs(rate_binance - rate_bybit)
            spread_bin_spot = abs(rate_binance)
            spread_bybit_spot = abs(rate_bybit)

            # Encontrar o melhor cenário
            best_spread = max(spread_inter, spread_bin_spot, spread_bybit_spot)
            
            # CASO 0: Não atingiu o mínimo
            if best_spread < self.min_spread:
                return False, None, None, best_spread

            # CASO 1: Arbitragem entre Exchanges (Futuro vs Futuro)
            if best_spread == spread_inter:
                side_bin = "SHORT" if rate_binance > rate_bybit else "LONG"
                side_by = "LONG" if rate_binance > rate_bybit else "SHORT"
                return True, side_bin, side_by, best_spread

            # CASO 2: Binance (Futuro vs Spot)
            elif best_spread == spread_bin_spot:
                side_bin = "SHORT" if rate_binance > 0 else "LONG"
                return True, side_bin, "SPOT_HEDGE", best_spread

            # CASO 3: Bybit (Futuro vs Spot)
            else:
                side_by = "SHORT" if rate_bybit > 0 else "LONG"
                return True, "SPOT_HEDGE", side_by, best_spread