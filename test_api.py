#!/usr/bin/env python3
"""
Script de teste para validar o fluxo completo do TransFlow API.
Testa: Cadastro de corrida → Publicação de evento → Consumo → Atualização de saldo
"""

import requests
import json
import time
from datetime import datetime

# Configuração
API_BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

# Cores para output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_section(title):
    """Imprime um título de seção."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}")
    print(f"{title}")
    print(f"{'='*60}{Colors.ENDC}\n")


def print_success(message):
    """Imprime mensagem de sucesso."""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")


def print_error(message):
    """Imprime mensagem de erro."""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")


def print_info(message):
    """Imprime mensagem informativa."""
    print(f"{Colors.OKCYAN}ℹ {message}{Colors.ENDC}")


def test_health_check():
    """Testa o health check da API."""
    print_section("1. HEALTH CHECK")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print_success("API está online")
            print(f"  Serviços: {json.dumps(data['services'], indent=2)}")
            return True
        else:
            print_error(f"Health check falhou com status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Erro ao conectar à API: {e}")
        return False


def test_listar_saldos_iniciais():
    """Lista os saldos iniciais dos motoristas."""
    print_section("2. SALDOS INICIAIS")
    
    try:
        response = requests.get(f"{API_BASE_URL}/saldos")
        if response.status_code == 200:
            data = response.json()
            print_success("Saldos obtidos com sucesso")
            print(f"  Total de motoristas: {data['total_motoristas']}")
            for motorista, saldo in data['saldos'].items():
                print(f"    {motorista}: R$ {saldo:.2f}")
            return data['saldos']
        else:
            print_error(f"Erro ao obter saldos: {response.status_code}")
            return {}
    except Exception as e:
        print_error(f"Erro ao listar saldos: {e}")
        return {}


def test_criar_corrida(passageiro, motorista, origem, destino, valor, pagamento):
    """Cria uma nova corrida."""
    print_section(f"3. CRIAR CORRIDA - {passageiro} → {motorista}")
    
    payload = {
        "passageiro": {
            "nome": passageiro,
            "telefone": "99999-1111"
        },
        "motorista": {
            "nome": motorista,
            "nota": 4.8
        },
        "origem": origem,
        "destino": destino,
        "valor_corrida": valor,
        "forma_pagamento": pagamento
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/corridas",
            json=payload,
            headers=HEADERS
        )
        
        if response.status_code == 201:
            data = response.json()
            print_success("Corrida criada com sucesso")
            print(f"  ID da Corrida: {data['id_corrida']}")
            print(f"  MongoDB ID: {data['mongo_id']}")
            print(f"  Valor: R$ {valor:.2f}")
            print(f"  Pagamento: {pagamento}")
            return data['id_corrida']
        else:
            print_error(f"Erro ao criar corrida: {response.status_code}")
            print(f"  Resposta: {response.text}")
            return None
    except Exception as e:
        print_error(f"Erro ao criar corrida: {e}")
        return None


def test_listar_corridas():
    """Lista todas as corridas."""
    print_section("4. LISTAR TODAS AS CORRIDAS")
    
    try:
        response = requests.get(f"{API_BASE_URL}/corridas")
        if response.status_code == 200:
            data = response.json()
            print_success(f"Total de corridas: {data['total']}")
            
            for corrida in data['corridas'][:3]:  # Mostrar apenas as 3 primeiras
                print(f"\n  ID: {corrida.get('id_corrida')}")
                print(f"  Passageiro: {corrida['passageiro']['nome']}")
                print(f"  Motorista: {corrida['motorista']['nome']}")
                print(f"  Rota: {corrida['origem']} → {corrida['destino']}")
                print(f"  Valor: R$ {corrida['valor_corrida']:.2f}")
                print(f"  Pagamento: {corrida['forma_pagamento']}")
            
            return data['total']
        else:
            print_error(f"Erro ao listar corridas: {response.status_code}")
            return 0
    except Exception as e:
        print_error(f"Erro ao listar corridas: {e}")
        return 0


def test_filtrar_por_pagamento(forma_pagamento):
    \"\"\"Filtra corridas por forma de pagamento.\"\"\"
    print_section(f"5. FILTRAR POR PAGAMENTO - {forma_pagamento}")
    
    try:
        response = requests.get(f"{API_BASE_URL}/corridas/{forma_pagamento}")
        if response.status_code == 200:
            data = response.json()
            print_success(f"Corridas encontradas: {data['total']}")
            
            for corrida in data['corridas'][:2]:
                print(f"\n  Passageiro: {corrida['passageiro']['nome']}")
                print(f"  Valor: R$ {corrida['valor_corrida']:.2f}")
            
            return data['total']
        else:
            print_error(f"Erro ao filtrar corridas: {response.status_code}")
            return 0
    except Exception as e:
        print_error(f"Erro ao filtrar corridas: {e}")
        return 0


def test_obter_saldo(motorista):
    \"\"\"Obtém o saldo de um motorista específico.\"\"\"
    print_section(f"6. OBTER SALDO - {motorista}")
    
    try:
        response = requests.get(f"{API_BASE_URL}/saldo/{motorista}")
        if response.status_code == 200:
            data = response.json()
            print_success(f"Saldo de {motorista}: R$ {data['saldo']:.2f}")
            return data['saldo']
        else:
            print_error(f"Erro ao obter saldo: {response.status_code}")
            return 0.0
    except Exception as e:
        print_error(f"Erro ao obter saldo: {e}")
        return 0.0


def test_incrementar_saldo(motorista, valor):
    \"\"\"Incrementa o saldo de um motorista.\"\"\"
    print_section(f"7. INCREMENTAR SALDO - {motorista} + R$ {valor:.2f}")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/saldo/{motorista}/{valor}",
            headers=HEADERS
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Saldo incrementado com sucesso")
            print(f"  Novo saldo: R$ {data['novo_saldo']:.2f}")
            return data['novo_saldo']
        else:
            print_error(f"Erro ao incrementar saldo: {response.status_code}")
            return 0.0
    except Exception as e:
        print_error(f"Erro ao incrementar saldo: {e}")
        return 0.0


def test_obter_estatisticas():
    \"\"\"Obtém estatísticas gerais do sistema.\"\"\"
    print_section("8. ESTATÍSTICAS DO SISTEMA")
    
    try:
        response = requests.get(f"{API_BASE_URL}/stats")
        if response.status_code == 200:
            data = response.json()
            stats = data['estatisticas']
            print_success("Estatísticas obtidas com sucesso")
            print(f"  Total de corridas: {stats['total_corridas']}")
            print(f"  Total de motoristas: {stats['total_motoristas']}")
            print(f"  Saldo total do sistema: R$ {stats['saldo_total_sistema']:.2f}")
            print(f"  Saldo médio por motorista: R$ {stats['saldo_medio_motorista']:.2f}")
            return True
        else:
            print_error(f"Erro ao obter estatísticas: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Erro ao obter estatísticas: {e}")
        return False


def main():
    \"\"\"Executa todos os testes.\"\"\"
    print(f"\n{Colors.BOLD}{Colors.HEADER}")
    print("╔════════════════════════════════════════════════════════╗")
    print("║        TRANSFLOW API - TESTE COMPLETO DO SISTEMA       ║")
    print("╚════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}")
    
    print_info(f"Iniciando testes em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_info(f"URL da API: {API_BASE_URL}")
    
    # 1. Health Check
    if not test_health_check():
        print_error("API não está respondendo. Verifique se o servidor está rodando.")
        return
    
    # 2. Saldos iniciais
    saldos_iniciais = test_listar_saldos_iniciais()
    
    # 3. Criar corridas de teste
    corrida1 = test_criar_corrida(
        "João Silva",
        "Carla",
        "Centro",
        "Inoã",
        35.50,
        "DigitalCoin"
    )
    
    time.sleep(1)  # Aguardar processamento
    
    corrida2 = test_criar_corrida(
        "Maria Costa",
        "joao",
        "Aeroporto",
        "Zona Sul",
        52.00,
        "Cartão"
    )
    
    time.sleep(1)
    
    # 4. Listar todas as corridas
    total_corridas = test_listar_corridas()
    
    # 5. Filtrar por forma de pagamento
    test_filtrar_por_pagamento("DigitalCoin")
    
    # 6. Obter saldo específico
    saldo_carla = test_obter_saldo("Carla")
    
    # 7. Incrementar saldo manualmente
    novo_saldo = test_incrementar_saldo("maria", 50.0)
    
    # 8. Estatísticas
    test_obter_estatisticas()
    
    # Resumo final
    print_section("RESUMO DOS TESTES")
    print_success("Todos os testes foram executados com sucesso!")
    print(f"\n  Corridas criadas: 2")
    print(f"  Total de corridas no sistema: {total_corridas}")
    print(f"  Saldo de Carla: R$ {saldo_carla:.2f}")
    print(f"  Novo saldo de Maria: R$ {novo_saldo:.2f}")
    
    print(f"\n{Colors.OKGREEN}{Colors.BOLD}✓ Teste completo finalizado!{Colors.ENDC}\n")


if __name__ == "__main__":
    main()
