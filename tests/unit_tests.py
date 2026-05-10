import pytest
import sqlite3
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timezone, timedelta

from src import extract, load, output
from src.transform import calcular_horario_local, filtrar_dados
from model import database, table_clima


class TestExtract:
    """Testes para o módulo de extração de dados."""

    def test_obter_api_key(self):
        """Testa se a função obter_api_key retorna a chave da API."""
        with patch('config.api_key', 'test_api_key_123'):
            api_key = extract.obter_api_key()
            assert api_key == 'test_api_key_123'

    def test_obter_dados_clima_sucesso(self, mocker):
        """Testa a extração de dados brutos com resposta bem-sucedida."""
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
        
        dados = extract.obter_dados_clima('São Paulo', 'api_key')
        
        assert dados['name'] == 'São Paulo'
        assert dados['weather'][0]['description'] == 'céu limpo'
        assert dados['main']['temp'] == 25.5
        assert dados['main']['feels_like'] == 25.0
        assert dados['main']['pressure'] == 1013
        assert dados['main']['humidity'] == 60
        assert dados['wind']['speed'] == 5.2
        assert dados['timezone'] == -10800

    def test_obter_dados_clima_cidade_nao_encontrada(self, mocker):
        """Testa a extração quando a cidade não é encontrada (404)."""
        mock_response = Mock()
        mock_response.status_code = 404
        
        mocker.patch('requests.get', return_value=mock_response)
        mocker.patch('builtins.print')
        
        dados = extract.obter_dados_clima('CidadeInexistente', 'api_key')
        
        assert dados is None

    def test_obter_dados_clima_api_invalida(self, mocker):
        """Testa a extração com chave da API inválida (401)."""
        mock_response = Mock()
        mock_response.status_code = 401
        
        mocker.patch('requests.get', return_value=mock_response)
        mocker.patch('builtins.print')
        
        dados = extract.obter_dados_clima('São Paulo', 'api_key_invalida')
        
        assert dados is None

    def test_obter_dados_clima_erro_conexao(self, mocker):
        """Testa a extração com erro de conexão."""
        import requests as req_module
        mocker.patch('requests.get', side_effect=req_module.RequestException('Erro de conexão'))
        mocker.patch('builtins.print')
        
        dados = extract.obter_dados_clima('São Paulo', 'api_key')
        
        assert dados is None


class TestTransform:
    """Testes para o módulo de transformação de dados."""

    def test_filtrar_dados_sucesso(self):
        """Testa a filtragem de dados brutos da API para dados normalizados."""
        dados_brutos = {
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

        dados_clima = filtrar_dados(dados_brutos)

        assert dados_clima['nome_cidade'] == 'São Paulo'
        assert dados_clima['condicao_tempo'] == 'céu limpo'
        assert dados_clima['temperatura'] == 25.5
        assert dados_clima['sensacao_termica'] == 25.0
        assert dados_clima['pressao'] == 1013
        assert dados_clima['umidade'] == 60
        assert dados_clima['velocidade_vento'] == 5.2
        assert dados_clima['timezone_offset'] == -10800

    def test_calcular_horario_local_timezone_positivo(self):
        """Testa o cálculo de horário local com timezone positivo."""
        timezone_offset = 7200  # +2 horas
        
        with patch('src.transform.datetime') as mock_datetime:
            mock_utc = datetime(2025, 5, 9, 12, 0, 0, tzinfo=timezone.utc)
            mock_datetime.now.return_value = mock_utc
            
            resultado = calcular_horario_local(timezone_offset)
            
            # Esperado: 12:00 + 2 horas = 14:00
            assert resultado.hour == 14

    def test_calcular_horario_local_timezone_negativo(self):
        """Testa o cálculo de horário local com timezone negativo."""
        timezone_offset = -10800  # -3 horas (São Paulo)
        
        with patch('src.transform.datetime') as mock_datetime:
            mock_utc = datetime(2025, 5, 9, 15, 0, 0, tzinfo=timezone.utc)
            mock_datetime.now.return_value = mock_utc
            
            resultado = calcular_horario_local(timezone_offset)
            
            # Esperado: 15:00 - 3 horas = 12:00
            assert resultado.hour == 12

    def test_calcular_horario_local_timezone_zero(self):
        """Testa o cálculo de horário local com timezone zero (UTC)."""
        timezone_offset = 0
        
        with patch('src.transform.datetime') as mock_datetime:
            mock_utc = datetime(2025, 5, 9, 12, 0, 0, tzinfo=timezone.utc)
            mock_datetime.now.return_value = mock_utc
            
            resultado = calcular_horario_local(timezone_offset)
            
            assert resultado.hour == 12


class TestOutput:
    """Testes para o módulo de saída de dados."""

    def test_exibir_dados_clima(self, mocker):
        """Testa se a função exibir_dados_clima imprime os dados corretamente."""
        mock_print = mocker.patch('builtins.print')
        
        dados_clima = {
            'nome_cidade': 'São Paulo',
            'condicao_tempo': 'céu limpo',
            'temperatura': 25.5,
            'sensacao_termica': 25.0,
            'pressao': 1013,
            'umidade': 60,
            'velocidade_vento': 5.2,
            'timezone_offset': -10800
        }
        
        with patch('src.transform.calcular_horario_local') as mock_horario:
            mock_horario.return_value = datetime(2025, 5, 9, 12, 30, 0)
            output.exibir_dados_clima(dados_clima)
        
        # Verifica se print foi chamado com os dados
        assert mock_print.call_count > 0
        calls = [str(call) for call in mock_print.call_args_list]
        call_str = ' '.join(calls)
        assert 'São Paulo' in call_str
        assert '25.5' in call_str


class TestDatabase:
    """Testes para o módulo de banco de dados."""

    def test_configurar_banco_dados(self):
        """Testa a configuração do banco de dados em memória."""
        with patch('sqlite3.connect') as mock_connect:
            mock_conexao = MagicMock()
            mock_cursor = MagicMock()
            mock_connect.return_value = mock_conexao
            mock_conexao.cursor.return_value = mock_cursor
            
            conexao, cursor = database.configurar_banco_dados()
            
            mock_connect.assert_called_once_with('weather.db')
            assert conexao == mock_conexao
            assert cursor == mock_cursor


class TestTableClima:
    """Testes para o módulo de tabela de clima."""

    def test_criar_tabela_clima(self):
        """Testa a criação da tabela clima."""
        mock_cursor = MagicMock()
        mock_conexao = MagicMock()
        
        table_clima.criar_tabela_clima(mock_cursor, mock_conexao)
        
        mock_cursor.execute.assert_called_once()
        mock_conexao.commit.assert_called_once()
        
        # Verifica se o SQL foi executado com a query correta
        executed_sql = mock_cursor.execute.call_args[0][0]
        assert 'CREATE TABLE IF NOT EXISTS clima' in executed_sql
        assert 'id INTEGER PRIMARY KEY' in executed_sql
        assert 'cidade TEXT' in executed_sql


class TestLoad:
    """Testes para o módulo de carregamento de dados."""

    def test_inserir_dados_clima(self, mocker):
        """Testa a inserção de dados de clima no banco de dados."""
        mock_cursor = MagicMock()
        mock_conexao = MagicMock()
        
        dados_clima = {
            'nome_cidade': 'São Paulo',
            'condicao_tempo': 'céu limpo',
            'temperatura': 25.5,
            'sensacao_termica': 25.0,
            'pressao': 1013,
            'umidade': 60,
            'velocidade_vento': 5.2,
            'timezone_offset': -10800
        }
        
        with patch('src.transform.calcular_horario_local') as mock_horario:
            mock_horario.return_value = datetime(2025, 5, 9, 12, 30, 0)
            mocker.patch('builtins.print')
            
            load.inserir_dados_clima(mock_cursor, mock_conexao, dados_clima)
        
        mock_cursor.execute.assert_called_once()
        mock_conexao.commit.assert_called_once()
        
        # Verifica se o INSERT foi executado
        executed_sql = mock_cursor.execute.call_args[0][0]
        assert 'INSERT INTO clima' in executed_sql

    def test_inserir_dados_clima_com_valores_corretos(self, mocker):
        """Testa se os valores corretos são inseridos."""
        mock_cursor = MagicMock()
        mock_conexao = MagicMock()
        
        dados_clima = {
            'nome_cidade': 'Rio de Janeiro',
            'condicao_tempo': 'nublado',
            'temperatura': 28.0,
            'sensacao_termica': 27.5,
            'pressao': 1010,
            'umidade': 75,
            'velocidade_vento': 3.5,
            'timezone_offset': -10800
        }
        
        with patch('src.transform.calcular_horario_local') as mock_horario:
            mock_horario.return_value = datetime(2025, 5, 9, 14, 15, 30)
            mocker.patch('builtins.print')
            
            load.inserir_dados_clima(mock_cursor, mock_conexao, dados_clima)
        
        # Verifica os parâmetros passados
        call_args = mock_cursor.execute.call_args
        valores_inseridos = call_args[0][1]
        
        assert valores_inseridos[0] == 'Rio de Janeiro'
        assert valores_inseridos[1] == 'nublado'
        assert valores_inseridos[2] == 28.0
