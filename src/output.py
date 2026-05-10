from src.transform import calcular_horario_local

def exibir_dados_clima(dados_clima):
    #Exibe os dados meteorológicos formatados.
    print('----------------------------------------------------------------')
    print(f'Dados meteorológicos para {dados_clima["nome_cidade"]} às {calcular_horario_local(dados_clima["timezone_offset"]).strftime("%H:%M")} do horário local')
    print()
    print(f'Condição do tempo: {dados_clima["condicao_tempo"].capitalize()}')
    print(f'Temperatura: {dados_clima["temperatura"]}°C')
    print(f'Sensação térmica: {dados_clima["sensacao_termica"]}°C')
    print(f'Pressão atmosférica: {dados_clima["pressao"]} hPa')
    print(f'Umidade: {dados_clima["umidade"]}%')
    print(f'Velocidade do vento: {dados_clima["velocidade_vento"]} m/s')
    print('----------------------------------------------------------------')
