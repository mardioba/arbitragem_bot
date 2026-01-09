import os
from datetime import datetime

from core.alerts import send_telegram_alert
from database.models import FundingHistory, TradeLog


class ArbitrageEngine:
    def __init__(self, binance, bybit, strategy, db_session, is_paper=True):
        self.binance = binance
        self.bybit = bybit
        self.strategy = strategy
        self.db = db_session
        self.is_paper = is_paper
        self.fee_total = 0.001  # Estimativa de 0.1% de custos totais

    def check_health(self):
        """Verifica se os saldos estão desequilibrados entre as exchanges"""
        try:
            # Em modo simulação, usamos valores fictícios para teste
            if self.is_paper:
                balance_bin = 30.0
                balance_bybit = 20.0
            else:
                # Em produção, busca o saldo real de Futuros/Derivativos
                balance_bin = self.binance.client.fetch_balance({"type": "swap"})[
                    "USDT"
                ]["total"]
                balance_bybit = self.bybit.client.fetch_balance({"type": "swap"})[
                    "USDT"
                ]["total"]

            total = balance_bin + balance_bybit
            if total > 0:
                percent_bin = (balance_bin / total) * 100

                # Se uma exchange tiver mais de 75% ou menos de 25% do total
                if percent_bin < 25 or percent_bin > 75:
                    msg = (
                        f"⚠️ *ALERTA DE MARGEM*\n"
                        f"Desequilíbrio detectado entre exchanges!\n"
                        f"Binance: {percent_bin:.1f}% (${balance_bin:.2f})\n"
                        f"Bybit: {100-percent_bin:.1f}% (${balance_bybit:.2f})\n"
                        f"👉 *Ação:* Considere rebalancear os fundos."
                    )
                    send_telegram_alert(msg)
        except Exception as e:
            print(f"Erro ao verificar saúde das margens: {e}")

    def execute_cycle(self, symbol):
        """Executa um ciclo completo de verificação e log"""
        try:
            # 1. Coleta taxas
            rate_bin = self.binance.get_funding_rate(symbol)
            rate_bybit = self.bybit.get_funding_rate(symbol)
            spread = rate_bin - rate_bybit

            # 2. Salva histórico (Inteligência de mercado)
            history = FundingHistory(
                pair=symbol, rate_binance=rate_bin, rate_bybit=rate_bybit, spread=spread
            )
            self.db.add(history)

            # 3. Verifica oportunidade
            # opp, side_bin, side_by, _ = self.strategy.check_opportunity(rate_bin, rate_bybit)
            opp, side_bin, side_by, spread_valor = self.strategy.check_opportunity(
                rate_bin, rate_bybit
            )

            if opp:
                lucro_liquido = abs(spread) - self.fee_total

                # Log da operação
                status_label = "SIMULATED" if self.is_paper else "REAL"
                new_log = TradeLog(
                    pair=symbol,
                    side_binance=side_bin,
                    side_bybit=side_by,
                    funding_binance=rate_bin,
                    funding_bybit=rate_bybit,
                    spread=spread,
                    profit_estimated=lucro_liquido,
                    status=status_label,
                )
                self.db.add(new_log)

                # Envia Alerta de Trade no Telegram
                msg = (
                    f"✅ *OPERAÇÃO DETECTADA ({status_label})*\n"
                    f"Par: {symbol}\n"
                    f"Spread: {spread:.6f}\n"
                    f"Lucro Est.: {lucro_liquido:.6f}\n"
                    f"Binance: {side_bin} | Bybit: {side_by}"
                )
                send_telegram_alert(msg)

            self.db.commit()

            # 4. Verifica saúde da banca ao final de cada ciclo
            self.check_health()

        except Exception as e:
            print(f"Erro no ciclo de execução: {e}")
            self.db.rollback()

    def close_all_positions(self, symbol):
        """Fecha todas as posições abertas em ambas as exchanges imediatamente"""
        print(f"🚨 EXECUTANDO SAÍDA DE EMERGÊNCIA PARA {symbol}...")
        try:
            # 1. Fecha na Binance (Independente de ser LONG ou SHORT, ele zera)
            self.binance.client.create_order(
                symbol=symbol,
                type="market",
                side=(
                    "sell"
                    if self.binance.get_position_side(symbol) == "LONG"
                    else "buy"
                ),
                amount=self.binance.get_position_amount(symbol),
                params={"reduceOnly": True},
            )

            # 2. Fecha na Bybit
            self.bybit.client.create_order(
                symbol=symbol,
                type="market",
                side=(
                    "sell" if self.bybit.get_position_side(symbol) == "LONG" else "buy"
                ),
                amount=self.bybit.get_position_amount(symbol),
                params={"reduceOnly": True},
            )

            send_telegram_alert(
                f"⚠️ *SAIDA DE EMERGENCE CONCLUÍDA*\nAs posições em {symbol} foram encerradas em ambas as exchanges para proteção de capital."
            )

        except Exception as e:
            error_msg = f"❌ *ERRO CRÍTICO NA SAÍDA DE EMERGÊNCIA*: {e}"
            print(error_msg)
            send_telegram_alert(error_msg)

    def check_risk_level(self, symbol):
        """Monitora o preço atual vs preço de liquidação"""
        try:
            # Busca dados da posição atual (exemplo simplificado)
            pos_binance = self.binance.get_position_details(symbol)

            liq_price = float(pos_binance["liquidationPrice"])
            mark_price = float(pos_binance["markPrice"])

            if liq_price > 0:
                # Calcula a distância percentual para a liquidação
                distance = abs(mark_price - liq_price) / mark_price * 100

                # Se estiver a menos de 10% da liquidação, sai de tudo!
                if distance < 10.0:
                    msg = f"🆘 *RISCO IMINENTE DE LIQUIDAÇÃO*\nO preço está a apenas {distance:.2f}% do ponto de ruptura. Iniciando fechamento forçado..."
                    send_telegram_alert(msg)
                    self.close_all_positions(symbol)

        except Exception as e:
            print(f"Erro ao monitorar risco: {e}")
