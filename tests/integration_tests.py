import pytest
import sqlite3
import os
from unittest.mock import Mock, patch
from datetime import datetime, timezone

from src import extract, transform, load, output
from model import database, table_clima


class TestFluxoIntegrado:
    """Testes de integração para o fluxo completo do programa."""

    @pytest.fixture
    def banco_dados_teste(self):
        """Cria um banco de dados SQLite em memória para testes."""
        conexao = sqlite3.connect(':memory:')
        cursor = conexao.cursor()
        table_clima.criar_tabela_clima(cursor, conexao)
        yield conexao, cursor
        conexao.close()

    def test_fluxo_completo_extracao_transformacao_carga(self, banco_dados_teste, mocker):
        """Testa o fluxo completo: extração → transformação → carga."""
        conexao, cursor = banco_dados_teste
        
        # Mock da resposta da API
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'São Paulo',
            'weather': [{'description': 'céu limpo'}],
            'main': {
                'temp': 25.5,
                'feels_like': 25.0,
                'pressure': 1013,
                'humidity': 60
            },
            'wind': {'speed': 5.2},
            'timezone': -10800
        }
        
        mocker.patch('requests.get', return_value=mock_response)
        mocker.patch('config.api_key', 'test_api_key')
        
        # Simula a extração
        api_key = extract.obter_api_key()
        dados = extract.obter_dados_clima('São Paulo', api_key)
        
        assert dados is not None
        assert dados['name'] == 'São Paulo'

        # Simula a transformação
        dados_clima = transform.filtrar_dados(dados)
        assert dados_clima['nome_cidade'] == 'São Paulo'
        
        # Simula o carregamento
        mocker.patch('builtins.print')
        load.inserir_dados_clima(cursor, conexao, dados_clima)
        
        # Verifica se os dados foram inseridos
        cursor.execute('SELECT * FROM clima WHERE cidade = ?', ('São Paulo',))
        resultado = cursor.fetchone()
        
        assert resultado is not None
        assert resultado[1] == 'São Paulo'
        assert resultado[3] == 25.5  # temperatura

    def test_fluxo_com_multiplas_cidades(self, banco_dados_teste, mocker):
        """Testa a inserção de dados de múltiplas cidades."""
        conexao, cursor = banco_dados_teste
        
        cidades_dados = [
            {
                'nome_cidade': 'São Paulo',
                'condicao_tempo': 'céu limpo',
                'temperatura': 25.5,
                'sensacao_termica': 25.0,
                'pressao': 1013,
                'umidade': 60,
                'velocidade_vento': 5.2,
                'timezone_offset': -10800
            },
            {
                'nome_cidade': 'Rio de Janeiro',
                'condicao_tempo': 'nublado',
                'temperatura': 28.0,
                'sensacao_termica': 27.5,
                'pressao': 1010,
                'umidade': 75,
                'velocidade_vento': 3.5,
                'timezone_offset': -10800
            }
        ]
        
        mocker.patch('builtins.print')
        mocker.patch('src.transform.calcular_horario_local', 
                    return_value=datetime(2025, 5, 9, 12, 30, 0))
        
        for dados in cidades_dados:
            load.inserir_dados_clima(cursor, conexao, dados)
        
        # Verifica se todas as cidades foram inseridas
        cursor.execute('SELECT COUNT(*) FROM clima')
        count = cursor.fetchone()[0]
        assert count == 2
        
        cursor.execute('SELECT cidade FROM clima ORDER BY cidade')
        cidades = [row[0] for row in cursor.fetchall()]
        assert 'Rio de Janeiro' in cidades
        assert 'São Paulo' in cidades

    def test_criar_tabela_e_inserir_dados(self, mocker):
        """Testa a criação da tabela e inserção de dados."""
        # Cria um banco de dados temporário
        conexao = sqlite3.connect(':memory:')
        cursor = conexao.cursor()
        
        # Cria a tabela
        table_clima.criar_tabela_clima(cursor, conexao)
        
        # Verifica se a tabela foi criada
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clima'")
        assert cursor.fetchone() is not None
        
        # Insere dados
        dados_clima = {
            'nome_cidade': 'Brasília',
            'condicao_tempo': 'parcialmente nublado',
            'temperatura': 26.0,
            'sensacao_termica': 25.5,
            'pressao': 1012,
            'umidade': 65,
            'velocidade_vento': 4.0,
            'timezone_offset': -10800
        }
        
        mocker.patch('builtins.print')
        mocker.patch('src.transform.calcular_horario_local', 
                    return_value=datetime(2025, 5, 9, 12, 30, 0))
        
        load.inserir_dados_clima(cursor, conexao, dados_clima)
        
        # Verifica se os dados foram inseridos
        cursor.execute('SELECT * FROM clima')
        resultado = cursor.fetchone()
        
        assert resultado is not None
        assert resultado[1] == 'Brasília'
        
        conexao.close()

    def test_exibir_dados_apos_insercao(self, banco_dados_teste, mocker):
        """Testa a exibição de dados após inserção no banco."""
        conexao, cursor = banco_dados_teste
        
        dados_clima = {
            'nome_cidade': 'Salvador',
            'condicao_tempo': 'ensolarado',
            'temperatura': 30.0,
            'sensacao_termica': 32.0,
            'pressao': 1011,
            'umidade': 70,
            'velocidade_vento': 6.0,
            'timezone_offset': -10800
        }
        
        mock_print = mocker.patch('builtins.print')
        mocker.patch('src.transform.calcular_horario_local', 
                    return_value=datetime(2025, 5, 9, 12, 30, 0))
        
        # Exibe os dados
        output.exibir_dados_clima(dados_clima)
        
        # Insere os dados
        load.inserir_dados_clima(cursor, conexao, dados_clima)
        
        # Verifica se foi impresso
        assert mock_print.call_count > 0
        
        # Verifica se os dados estão no banco
        cursor.execute('SELECT * FROM clima WHERE cidade = ?', ('Salvador',))
        resultado = cursor.fetchone()
        assert resultado is not None

    def test_tratamento_de_erro_com_cidade_invalida(self, mocker):
        """Testa o tratamento de erro quando a cidade não existe."""
        mock_response = Mock()
        mock_response.status_code = 404
        
        mocker.patch('requests.get', return_value=mock_response)
        mock_print = mocker.patch('builtins.print')
        
        dados = extract.obter_dados_clima('CidadeQueNaoExiste', 'api_key')
        
        assert dados is None
        mock_print.assert_called_once()

    def test_verificar_estrutura_tabela(self, banco_dados_teste):
        """Testa se a tabela foi criada com as colunas corretas."""
        conexao, cursor = banco_dados_teste
        
        cursor.execute("PRAGMA table_info(clima)")
        colunas = cursor.fetchall()
        
        nomes_colunas = [col[1] for col in colunas]
        
        assert 'id' in nomes_colunas
        assert 'cidade' in nomes_colunas
        assert 'condicao_tempo' in nomes_colunas
        assert 'temperatura_celsius' in nomes_colunas
        assert 'sensacao_termica_celsius' in nomes_colunas
        assert 'pressao_hpa' in nomes_colunas
        assert 'umidade_percentual' in nomes_colunas
        assert 'velocidade_vento_ms' in nomes_colunas
        assert 'horario_local' in nomes_colunas


class TestErrosDados:
    """Testes para tratamento de erros nos dados."""

    def test_api_retorna_status_diferente(self, mocker):
        """Testa quando a API retorna um status inesperado."""
        mock_response = Mock()
        mock_response.status_code = 500
        
        mocker.patch('requests.get', return_value=mock_response)
        mock_print = mocker.patch('builtins.print')
        
        dados = extract.obter_dados_clima('São Paulo', 'api_key')
        
        assert dados is None
        mock_print.assert_called_once()

    def test_resposta_json_incompleta(self, mocker):
        """Testa quando a resposta JSON está incompleta."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = KeyError('weather')
        
        mocker.patch('requests.get', return_value=mock_response)
        mocker.patch('builtins.print')
        
        with pytest.raises(Exception):
            dados = extract.obter_dados_clima('São Paulo', 'api_key')
