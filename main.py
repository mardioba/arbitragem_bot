import os
import time
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# Importações dos nossos módulos
from database.models import Base, TradeLog
from exchange.connector import ExchangeInterface
from core.strategy import FundingStrategy
from core.engine import ArbitrageEngine

# 1. Carregar Configurações
load_dotenv()
MODO_SIMULACAO = os.getenv('MODO_SIMULACAO', 'True') == 'True'
BANCA_INICIAL = float(os.getenv('BANCA_INICIAL', 50.0))
SIMBOLOS = os.getenv('SIMBOLOS', 'BTC/USDT').split(',')
INTERVALO = int(os.getenv('INTERVALO_CHECK', 300))

# 2. Configurar Banco de Dados
engine_db = create_engine('sqlite:///database/arbitragem.db')
Base.metadata.create_all(engine_db)
Session = sessionmaker(bind=engine_db)
session = Session()

def run_bot():
    print(f"--- Iniciando Bot (Modo Simulação: {MODO_SIMULACAO}) ---")
    
    # 3. Inicializar Conectores
    binance = ExchangeInterface(
        'binance', 
        os.getenv('BINANCE_API_KEY'), 
        os.getenv('BINANCE_SECRET'), 
        paper=MODO_SIMULACAO
    )
    bybit = ExchangeInterface(
        'bybit', 
        os.getenv('BYBIT_API_KEY'), 
        os.getenv('BYBIT_SECRET'), 
        paper=MODO_SIMULACAO
    )
    
    strategy = FundingStrategy(min_spread=0.0001) # 0.01%
    bot = ArbitrageEngine(binance, bybit, strategy, session, is_paper=MODO_SIMULACAO)

    # 4. Loop Principal
    while True:
        try:
            for par in SIMBOLOS:
                print(f"Verificando {par}...")
                bot.execute_cycle(par.strip())
            
            print(f"Aguardando {INTERVALO} segundos para o próximo ciclo...")
            time.sleep(INTERVALO)
            
        except KeyboardInterrupt:
            print("Bot parado pelo usuário.")
            break
        except Exception as e:
            print(f"Erro no ciclo: {e}")
            time.sleep(10) # Evita spam de erro

if __name__ == "__main__":
    run_bot()