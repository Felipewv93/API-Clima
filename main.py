from model import database, table_clima
from src import extract, transform, load, output

    
def main():
    #Função principal do programa.
    cidade = extract.obter_cidade()
    api_key = extract.obter_api_key()
    dados = extract.obter_dados_clima(cidade, api_key)

    if dados:
        dados_clima = transform.filtrar_dados(dados)
        output.exibir_dados_clima(dados_clima)
        
        conexao,cursor = database.configurar_banco_dados()
        
        table_clima.criar_tabela_clima(cursor, conexao)
        load.inserir_dados_clima(cursor, conexao, dados_clima)
        conexao.close()

if __name__ == '__main__':
    main()
