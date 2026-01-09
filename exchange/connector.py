import ccxt

class ExchangeInterface:
    def __init__(self, exchange_id, api_key, secret, paper=True):
        # Configuração base
        config = {
            'apiKey': api_key if api_key else None,
            'secret': secret if secret else None,
            'enableRateLimit': True,
            'options': {'defaultType': 'swap'} 
        }
        
        self.client = getattr(ccxt, exchange_id)(config)
        
        if paper:
            # Importante: Bybit Testnet usa URLs diferentes
            self.client.set_sandbox_mode(True)

        try:
            # Tenta carregar mercados. Se falhar por API key, ignora e usa dados públicos
            self.client.load_markets()
        except ccxt.AuthenticationError:
            print(f"⚠️ Aviso [{exchange_id}]: API Key inválida ou ausente. Usando apenas dados públicos.")
        except Exception as e:
            print(f"❌ Erro ao iniciar {exchange_id}: {e}")

    def get_funding_rate(self, symbol):
        try:
            # fetchFundingRate é um endpoint PÚBLICO na maioria das exchanges
            funding = self.client.fetch_funding_rate(symbol)
            return funding['funding_rate'] if 'funding_rate' in funding else funding['fundingRate']
        except Exception as e:
            print(f"❌ Erro Funding {self.client.id}: {e}")
            return 0.0