import sqlite3

def configurar_banco_dados():
    #Configura a conexão com o banco de dados SQLite.
    conexao = sqlite3.connect('data/weather.db')
    cursor = conexao.cursor()
    return conexao, cursor
