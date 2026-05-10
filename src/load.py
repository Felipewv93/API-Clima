from src.transform import calcular_horario_local

def inserir_dados_clima(cursor, conexao, dados_clima):
    #Insere os dados meteorológicos no banco de dados.
    cursor.execute('''INSERT INTO clima (cidade, condicao_tempo, temperatura_celsius, sensacao_termica_celsius, pressao_hpa, umidade_percentual, velocidade_vento_ms, horario_local)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                   (dados_clima["nome_cidade"], dados_clima["condicao_tempo"], dados_clima["temperatura"], dados_clima["sensacao_termica"], dados_clima["pressao"], dados_clima["umidade"], dados_clima["velocidade_vento"], calcular_horario_local(dados_clima["timezone_offset"]).strftime("%H:%M:%S")))
    conexao.commit()
    print('Dados inseridos com sucesso na tabela clima.')
