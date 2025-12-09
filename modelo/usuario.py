from datetime import datetime

class Usuario:
    def __init__(self, nome, id_usuario, senha):
        self.__nome = nome
        self.__id = id_usuario
        self.__senha = senha
        self.__lockers_reservados = []
        self.__historico_reservas = []

    # --- GETTERS (Encapsulamento) ---
    def get_nome(self):
        return self.__nome

    def get_id(self):
        return self.__id

    # --- NOVO: O método que faltava ---
    def get_senha(self):
        return self.__senha
    # ---------------------------------

    def verificar_senha(self, senha_digitada):
        return self.__senha == senha_digitada
    
    def set_senha(self, nova_senha):
        self.__senha = nova_senha
    
    def get_historico_reservas(self):
        return self.__historico_reservas
    
    def get_lockers_reservados(self):
        return self.__lockers_reservados

    # --- LÓGICA DE NEGÓCIO ---

    def reservar_locker(self, locker):
        # 1. Verifica limite de 3 lockers
        if len(self.__lockers_reservados) >= 3:
            print(f"❌ {self.__nome}, você atingiu o limite máximo de 3 lockers!")
            return False

        # 2. Verifica se já tem este locker específico
        for l in self.__lockers_reservados:
            if l.get_id() == locker.get_id():
                print(f"⚠ {self.__nome}, você já possui o Locker {locker.get_id()} reservado.")
                return False

        # 3. Tenta reservar no objeto Locker
        if locker.reservar(self):
            self.__lockers_reservados.append(locker)
            
            # 4. Registra no Histórico
            self.__historico_reservas.append({
                'locker_id': locker.get_id(),
                'data_reserva': datetime.now(),
                'tipo': locker.get_tamanho(),
                'status': 'Reservado',
                'data_liberacao': None
            })
            return True
        return False

    def liberar_locker(self, locker):
        # Verifica se o locker está na lista do usuário
        # Nota: Precisamos buscar pelo ID para garantir que é o objeto certo da lista
        locker_alvo = None
        for l in self.__lockers_reservados:
            if l.get_id() == locker.get_id():
                locker_alvo = l
                break
        
        if locker_alvo:
            # Chama o método do locker (que retorna sucesso e mensagem)
            sucesso, msg_atraso = locker_alvo.liberar()
            
            if sucesso:
                self.__lockers_reservados.remove(locker_alvo)
                
                # (O print aqui é opcional agora, pois o site mostrará o flash)
                if msg_atraso:
                    print(f"\n🚨 {msg_atraso}")

                # Atualiza o Histórico
                for reserva in reversed(self.__historico_reservas):
                    if reserva['locker_id'] == locker.get_id() and reserva['status'] == 'Reservado':
                        reserva['data_liberacao'] = datetime.now()
                        reserva['status'] = 'Liberado' if not msg_atraso else 'Devolvido com Atraso'
                        break
                
                # --- CORREÇÃO PRINCIPAL AQUI ---
                # Retorna a tupla (True, Mensagem) para o app.py entender
                return True, msg_atraso
        
        print(f"⚠ {self.__nome} não possui o Locker {locker.get_id()} reservado.")
        # --- CORREÇÃO SECUNDÁRIA AQUI ---
        return False, None
    
class Administrador(Usuario):
    def __init__(self, nome, id_usuario, senha):
        super().__init__(nome, id_usuario, senha)
        self.__is_admin = True

    # Métodos administrativos
    
    def adicionar_locker(self, sistema, locker):
        sistema.admin_adicionar_locker(locker)

    def remover_locker(self, sistema, id_locker):
        sistema.admin_remover_locker(id_locker)

    def gerenciar_manutencao(self, sistema, id_locker):
        locker = sistema.buscar_locker(id_locker)
        if locker:
            if locker.get_status() == "LIVRE":
                locker.set_status("MANUTENCAO")
                print(f"🔧 Admin: Locker {id_locker} entrou em MANUTENÇÃO.")
            elif locker.get_status() == "MANUTENCAO":
                locker.set_status("LIVRE")
                print(f"✅ Admin: Locker {id_locker} voltou a ficar LIVRE.")
            else:
                print(f"❌ Admin: Não é possível dar manutenção em locker OCUPADO.")
            
            sistema.salvar_dados()
        else:
            print("❌ Locker não encontrado.")

    def redefinir_senha_usuario(self, sistema, id_usuario, nova_senha):
        return sistema.admin_redefinir_senha(id_usuario, nova_senha)
    
    def gerar_relatorio_sistema(self, sistema):
        sucesso, mensagem = sistema.gerar_relatorio_txt()
        if sucesso:
            print(f"📄 Relatório gerado com sucesso em: {mensagem}")
        else:
            print(f"❌ Erro ao gerar relatório: {mensagem}")