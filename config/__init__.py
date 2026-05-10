import os
from dotenv import load_dotenv

# Obtém o diretório da pasta config
config_dir = os.path.dirname(os.path.abspath(__file__))

# Carrega variáveis do arquivo .env
load_dotenv(os.path.join(config_dir, '.env'))

# Define a chave da API
api_key = os.getenv('api_key')
