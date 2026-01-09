🚀 Crypto Funding Arbitrage Bot

Um sistema de arbitragem de Funding Rate (Taxa de Financiamento) profissional, modular e persistente, projetado para operar entre Binance e Bybit. Este bot foi construído com foco em segurança, permitindo simulações realistas antes da execução em conta real.
📌 Sobre o Projeto

O objetivo deste bot é explorar as discrepâncias entre as taxas de funding de diferentes corretoras. Ao abrir simultaneamente uma posição de LONG em uma exchange e SHORT na outra, o bot busca lucrar com o recebimento líquido das taxas, mantendo uma exposição direcional nula (Hedge).
Diferenciais

    Modo Dry-Run Nativo: Alterne entre simulação e real apenas via .env, sem alterar o core do código.

    Persistência de Dados: Armazenamento automático de spreads e execuções em SQLite para auditoria futura.

    Dashboard em Tempo Real: Interface web integrada com Streamlit para monitoramento de lucros e evolução de patrimônio.

    Foco em Segurança: Estrutura modular que isola a lógica de estratégia da execução final.

📂 Estrutura do Projeto
Plaintext

arbitragem_bot/<br/>
├── core/           # Lógica de arbitragem e motor de execução <br/>
├── exchange/       # Conectores de API (Abstração CCXT)<br/>
├── database/       # Modelagem de dados e persistência SQLite<br/>
├── web/            # Dashboard Streamlit<br/>
├── config.py       # Gerenciamento de configurações<br/>
├── main.py         # Orquestrador do bot 24/7<br/>
└── .env            # Chaves de API e variáveis de ambiente<br/>

🛠️ Instalação e Configuração
Pré-requisitos

    Python 3.11 ou superior

    Debian 12 (Bookworm) ou similar (recomendado para rodar 24/7)

Passo a Passo

    Clonar o repositório:
    Bash

git clone https://github.com/seu-usuario/arbitragem-funding-bot.git
cd arbitragem-funding-bot

Criar ambiente virtual e instalar dependências:
Bash

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

Configurar Variáveis de Ambiente: Crie um arquivo .env na raiz do projeto:
Snippet de código

    BINANCE_API_KEY=sua_chave
    BINANCE_SECRET=seu_secret
    BYBIT_API_KEY=sua_chave
    BYBIT_SECRET=seu_secret

    MODO_SIMULACAO=True
    BANCA_INICIAL=50.0
    SIMBOLOS=BTC/USDT:USDT
    INTERVALO_CHECK=300

🚀 Execução
Rodando o Bot (Motor)
Bash

python main.py

Rodando o Dashboard (Visualização)
Bash

streamlit run web/app.py

📈 Dashboard

O dashboard integrado oferece:

    Equity Curve: Visualização do crescimento da banca inicial somada ao lucro acumulado.

    Spread Volatility: Gráfico em tempo real da diferença entre as taxas das exchanges.

    Métricas de Performance: Lucro total, rentabilidade percentual e modo de operação atual.

⚙️ Operação em Produção (Debian/Linux)

Para rodar 24/7, recomenda-se o uso do systemd:

    Edite o arquivo funding-bot.service fornecido.

    Mova para /etc/systemd/system/.

    Execute sudo systemctl enable --now funding-bot.

🛡️ Disclaimer (Aviso Legal)

Este software foi desenvolvido para fins educacionais e de estudo. O mercado de criptomoedas envolve riscos elevados. O uso em conta real é de inteira responsabilidade do usuário. Simule exaustivamente antes de operar com capital real.

Desenvolvido com 🧠 e focado em 📈. Se este projeto foi útil para você, considere deixar uma ⭐ no repositório!
