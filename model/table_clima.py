def criar_tabela_clima(cursor, conexao):
    #Cria a tabela clima no banco de dados se não existir.
    cursor.execute('''CREATE TABLE IF NOT EXISTS clima (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   cidade TEXT,
                   condicao_tempo TEXT,
                   temperatura_celsius REAL,
                   sensacao_termica_celsius REAL,
                   pressao_hpa INTEGER,
                   umidade_percentual INTEGER,
                   velocidade_vento_ms REAL,
                   horario_local TEXT
                   )''')
    conexao.commit()
