from datetime import datetime, timezone, timedelta
from src.extract import obter_dados_clima


def filtrar_dados(dados):

    dados_clima = {
                'nome_cidade': dados['name'],
                'condicao_tempo': dados['weather'][0]['description'],
                'temperatura': dados['main']['temp'],
                'sensacao_termica': dados['main']['feels_like'],
                'pressao': dados['main']['pressure'],
                'umidade': dados['main']['humidity'],
                'velocidade_vento': dados['wind']['speed'],
                'timezone_offset': dados['timezone']
            }
    return dados_clima

def calcular_horario_local(timezone_offset):
    #Calcula o horário local com base no offset do fuso horário.
    fuso_horario = timezone_offset / 3600
    horario_utc = datetime.now(timezone.utc)
    horario_local = horario_utc + timedelta(hours=fuso_horario)
    return horario_local
