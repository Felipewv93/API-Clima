import requests
import config

def obter_cidade():
    #Solicita ao usuário o nome da cidade.
    cidade = input('Digite o nome da cidade que deseja verificar: ').strip()
    return cidade

def obter_api_key():
    #Retorna a chave da API OpenWeatherMap.
    api_key = config.api_key
    return api_key

def obter_dados_clima(cidade, api_key):
    #Obtém dados meteorológicos da API OpenWeatherMap.
    try:
        url = f'https://api.openweathermap.org/data/2.5/weather?q={cidade}&lang=pt_br&units=metric&appid={api_key}'

        resposta = requests.get(url)
        
        if resposta.status_code == 200:
            dados = resposta.json()
            return dados
        
        elif resposta.status_code == 401:
            print('Chave da API inválida. Verifique sua chave e tente novamente.')
        elif resposta.status_code == 404:
            print('Cidade não encontrada. Verifique o nome e tente novamente.')
        else:
            print(f'Não foi possível obter os dados meteorológicos. Código de status: {resposta.status_code}')
            return None
        
    except requests.RequestException as e:
        print(f'Erro ao conectar à API: {e}')
        return None
    