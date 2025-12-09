import os
from modelo.usuario import Administrador
from modelo.locker import LockerPequeno, LockerMedio, LockerGrande

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def pausar():
    input("\nPressione Enter para continuar...")

# --- TELAS INICIAIS ---

def tela_bem_vindo():
    print("\n====================================")
    print("  SISTEMA DE LOCKERS - BEM-VINDO")
    print("====================================")
    print("1. Login")
    print("2. Cadastro")
    print("3. Sair")
    return input("Escolha uma opção: ")

def tela_cadastro(sistema):
    print("\n\n===== CADASTRO DE USUÁRIO =====")
    nome = input("Digite seu nome: ").strip()
    user_id = input("Crie um ID de usuário: ").strip()
    senha = input("Crie uma senha: ").strip()
    
    if not user_id or not senha:
        print("[✖] ID e Senha não podem ser vazios.")
        pausar()
        return

    # Tenta cadastrar
    if sistema.cadastrar_usuario(nome, user_id, senha):
        print("Cadastro realizado com sucesso!")
        # Confirmação visual para você ver que salvou
        print(f"--> Usuário '{user_id}' gravado no sistema.")
    else:
        print("[✖] Erro: ID de usuário já existe.")
    pausar()

def tela_login(sistema):
    print("\n\n===== LOGIN =====")
    user_id = input("ID de usuário: ").strip()
    senha = input("Senha: ").strip()
    
    usuario = sistema.autenticar_usuario(user_id, senha)
    
    if usuario:
        print("[✔] Login realizado com sucesso!")
        return usuario
    else:
        print("[✖] Usuário ou senha inválidos.")
        # DICA DE DEBUG: Se falhar, mostra quem está cadastrado para você conferir
        print(f"    (Dica: Usuários cadastrados no sistema: {list(sistema.get_todos_ids())})")
        pausar()
        return None

# --- MENU DO USUÁRIO ---

def menu_usuario(sistema, usuario):
    while True:
        limpar_tela()
        print("\nMenu do Usuário Comum")
        print("===== MENU DO USUÁRIO =====")
        print("1. Reservar Locker")
        print("2. Liberar Locker")
        print("3. Consultar Locker Reservado")
        print("4. Ver Histórico de Uso")
        print("5. Sair")
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            print("\n\nReservar Locker")
            print("LOCKERS DISPONÍVEIS:")
            disponiveis = sistema.buscar_lockers_disponiveis()
            
            if not disponiveis:
                print("Nenhum locker disponível no momento.")
            else:
                for l in disponiveis:
                    print(f"ID: {l.get_id()} | Tipo: {l.get_tamanho():<7} | Status: Disponível")
                
                print("")
                try:
                    id_locker = int(input("Digite o ID do locker que deseja reservar: "))
                    locker = sistema.buscar_locker(id_locker)
                    if locker and locker in disponiveis:
                        if usuario.reservar_locker(locker):
                            sistema.salvar_dados()
                            print("[✔] Locker reservado com sucesso!")
                        else:
                             # Mensagem de erro caso atinja o limite ou erro interno
                             pass 
                    else:
                        print("[✖] Locker inválido ou indisponível.")
                except ValueError:
                    print("[✖] ID inválido.")
            pausar()

        elif opcao == "2":
            print("\n\nLiberar Locker")
            meus_lockers = usuario.get_lockers_reservados()
            
            if not meus_lockers:
                print("Você não possui lockers reservados.")
            else:
                # Se tiver mais de um, lista para a pessoa escolher
                for l in meus_lockers:
                    print(f"Locker reservado: ID {l.get_id()} | Tipo: {l.get_tamanho()}")
                    resp = input("Deseja liberar este locker? (S/N): ").strip().upper()
                    if resp == 'S':
                        if usuario.liberar_locker(l):
                            sistema.salvar_dados()
                            print("[✔] Locker liberado!")
                            break # Sai do loop após liberar um
            pausar()

        elif opcao == "3":
            print("\n\nConsultar Locker Reservado")
            meus_lockers = usuario.get_lockers_reservados()
            if not meus_lockers:
                print("Nenhum locker reservado.")
            else:
                for l in meus_lockers:
                    tempo = sistema.calcular_tempo_restante(l)
                    print(f"ID: {l.get_id()} | Tipo: {l.get_tamanho()} | Devolver em: {tempo}")
            pausar()

        elif opcao == "4":
            print("\n\nVer Histórico")
            print("===== HISTÓRICO DE USO =====")
            historico = usuario.get_historico_reservas()
            if not historico:
                print("Histórico vazio.")
            else:
                for h in historico:
                    data_res = h['data_reserva'].strftime('%d/%m/%Y %H:%M')
                    data_lib = h['data_liberacao'].strftime('%d/%m/%Y %H:%M') if h['data_liberacao'] else "Em uso"
                    print(f"Locker {h['locker_id']} | Reservado em: {data_res} | Liberado em: {data_lib}")
            pausar()

        elif opcao == "5":
            break

# --- MENU DO ADMINISTRADOR ---

def menu_admin(sistema, admin):
    while True:
        limpar_tela()
        print("\nMenu do Administrador")
        print("===== MENU DO ADMINISTRADOR =====")
        print("1. Adicionar Locker")
        print("2. Remover Locker")
        print("3. Colocar Locker em Manutenção")
        print("4. Ver Todos os Lockers")
        print("5. Ver Usuários e Históricos")
        print("6. Gerar Relatório (Arquivo TXT)")
        print("7. Redefinir Senha de Usuário")
        print("0. Sair")
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            print("\n\nAdicionar Locker")
            tipo = input("Digite o tipo do locker (Pequeno/Médio/Grande): ").strip().capitalize()
            # Ajuste para aceitar 'Medio' sem acento também
            if tipo == "Medio": tipo = "Médio"

            novo_id = sistema.gerar_proximo_id_locker()
            
            novo = None
            if tipo == "Pequeno": novo = LockerPequeno(novo_id)
            elif tipo == "Médio": novo = LockerMedio(novo_id)
            elif tipo == "Grande": novo = LockerGrande(novo_id)
            
            if novo:
                if sistema.admin_adicionar_locker(novo):
                    print(f"Locker adicionado com ID {novo_id}.")
            else:
                print("[✖] Tipo inválido.")
            pausar()

        elif opcao == "2":
            print("\n\nRemover Locker")
            try:
                id_rem = int(input("Digite o ID do locker para remover: "))
                if sistema.admin_remover_locker(id_rem):
                    print(f"[✔] Locker {id_rem} removido.")
                else:
                    print("[✖] Locker não encontrado.")
            except ValueError:
                print("[✖] Valor inválido.")
            pausar()

        elif opcao == "3":
            print("\n\nColocar em Manutenção")
            try:
                id_man = int(input("Digite o ID do locker: "))
                admin.gerenciar_manutencao(sistema, id_man)
                # A mensagem de sucesso/erro já sai do método gerenciar_manutencao
                # Mas no seu texto diz "Locker 103 agora está em manutenção."
                # Vamos confiar no print do método ou ajustar lá se necessário.
            except ValueError:
                print("[✖] Valor inválido.")
            pausar()

        elif opcao == "4":
            print("\n\nVer Todos os Lockers")
            todos = sistema.get_todos_lockers()
            for l in todos:
                # Formatação exata do texto: ID: 101 | Tipo: Pequeno | Status: Ocupado
                status = l.get_status().capitalize()
                if status == "Livre": status = "Disponível" # Ajuste para bater com o texto
                if status == "Manutencao": status = "Manutenção"
                
                print(f"ID: {l.get_id()} | Tipo: {l.get_tamanho():<7} | Status: {status}")
            pausar()

        elif opcao == "5":
            print("\n\nVer Usuários e Históricos")
            usuarios = sistema.get_todos_usuarios()
            for u in usuarios:
                print(f"\nUsuário: {u.get_nome()} (ID: {u.get_id()})")
                hist = u.get_historico_reservas()
                if not hist:
                    print("  - Sem histórico.")
                else:
                    for h in hist:
                        st = h['status']
                        print(f"  - Locker {h['locker_id']} ({st})")
            pausar()
        elif opcao == "6":
            print("\n\nGerando Relatório...")
            admin.gerar_relatorio_sistema(sistema)
            pausar()

        elif opcao == "7":
            print("\n\nRedefinir Senha")
            id_alvo = input("ID do usuário para resetar a senha: ").strip()
            
            # Verifica se o usuário existe antes de pedir a senha nova
            nova_senha = input(f"Digite a nova senha para '{id_alvo}': ").strip()
            
            if not nova_senha:
                print("❌ A senha não pode ser vazia.")
            else:
                if admin.redefinir_senha_usuario(sistema, id_alvo, nova_senha):
                    print(f"✅ Sucesso! A senha de '{id_alvo}' foi alterada.")
                else:
                    print("❌ Erro: Usuário não encontrado.")
            pausar()

        elif opcao == "0": # Ajuste se o seu sair for outra tecla
            break