#!/bin/bash

# 1. Atualizar o sistema e instalar dependências
echo "--- Atualizando sistema e instalando dependências ---"
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git sqlite3 screen curl

# 2. Criar estrutura de pastas
echo "--- Criando pastas do projeto ---"
mkdir -p ~/ROBO/arbitragem_bot/database
mkdir -p ~/ROBO/arbitragem_bot/core
mkdir -p ~/ROBO/arbitragem_bot/exchange
mkdir -p ~/ROBO/arbitragem_bot/web
cd ~/ROBO/arbitragem_bot

# 3. Criar ambiente virtual Python
echo "--- Configurando Ambiente Virtual ---"
python3 -m venv venv
source venv/bin/activate

# 4. Instalar bibliotecas necessárias
echo "--- Instalando bibliotecas Python ---"
pip install --upgrade pip
pip install ccxt sqlalchemy python-dotenv pandas streamlit

# 5. Criar o arquivo .env base (se não existir)
if [ ! -f .env ]; then
  echo "--- Criando arquivo .env base ---"
  cat <<EOT >> .env
BINANCE_API_KEY=
BINANCE_SECRET=
BYBIT_API_KEY=
BYBIT_SECRET=
MODO_SIMULACAO=True
BANCA_INICIAL=50.0
SIMBOLOS=BTC/USDT:USDT
INTERVALO_CHECK=300
EOT
fi

# 6. Configurar o Systemd (Serviço para rodar 24/7)
echo "--- Configurando Serviço Systemd ---"
USER_NAME=$(whoami)
SERVICE_PATH="/etc/systemd/system/funding-bot.service"

sudo bash -c "cat <<EOT > $SERVICE_PATH
[Unit]
Description=Bot de Arbitragem de Funding 24/7
After=network.target

[Service]
User=$USER_NAME
WorkingDirectory=/home/$USER_NAME/ROBO/arbitragem_bot
ExecStart=/home/$USER_NAME/ROBO/arbitragem_bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOT"

# 7. Ativar o serviço
sudo systemctl daemon-reload
sudo systemctl enable funding-bot

echo "--------------------------------------------------------"
echo "✅ SETUP CONCLUÍDO COM SUCESSO!"
echo "1. Coloque seus arquivos .py nas pastas correspondentes."
echo "2. Edite o arquivo .env com suas chaves: nano .env"
echo "3. Inicie o bot com: sudo systemctl start funding-bot"
echo "4. Verifique os logs com: journalctl -u funding-bot -f"
echo "--------------------------------------------------------"