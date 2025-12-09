import json
import os
from datetime import datetime
from modelo.locker import LockerPequeno, LockerMedio, LockerGrande
from modelo.usuario import Usuario, Administrador

class SistemaLocker:
    def __init__(self, arquivo_dados="Data/sistema_dados.json"):
        self.__usuarios = {}
        self.__lockers = {}
        self.__arquivo_dados = arquivo_dados
        
        if not self.carregar_dados():
            self.__inicializar_dados_padrao()

    # ... (MÉTODOS CARREGAR_DADOS E INICIALIZAR_DADOS CONTINUAM IGUAIS) ...
    # Copie o carregar_dados e inicializar_dados do seu código anterior aqui
    # Vou omitir para economizar espaço, mas mantenha-os!
    

    def __inicializar_dados_padrao(self):
        # (Mantenha igual ao anterior)
        admin = Administrador("Ivonei", "admin01", "1234")
        user = Usuario("Carlos", "user01", "abcd")
        self.__usuarios["admin01"] = admin
        self.__usuarios["user01"] = user
        self.__lockers[101] = LockerPequeno(101)
        self.__lockers[102] = LockerMedio(102)
        self.__lockers[103] = LockerGrande(103)

    # --- NOVOS MÉTODOS PARA SUPORTAR O MENU ---

    def cadastrar_usuario(self, nome, user_id, senha):
        if user_id in self.__usuarios:
            return False # Já existe
        
        novo_usuario = Usuario(nome, user_id, senha)
        self.__usuarios[user_id] = novo_usuario
        self.salvar_dados()
        return True

    def gerar_proximo_id_locker(self):
        # Pega o maior ID existente e soma 1. Se não houver lockers, começa no 101.
        if not self.__lockers:
            return 101
        return max(self.__lockers.keys()) + 1

    def admin_adicionar_locker(self, locker):
        self.__lockers[locker.get_id()] = locker
        self.salvar_dados()
        return True

    def admin_remover_locker(self, id_locker):
        if id_locker in self.__lockers:
            del self.__lockers[id_locker]
            self.salvar_dados()
            return True
        return False

    def get_todos_usuarios(self):
        return self.__usuarios.values()

    def get_todos_lockers(self):
        return sorted(self.__lockers.values(), key=lambda x: x.get_id())

    # --- MÉTODOS JÁ EXISTENTES ---
    def autenticar_usuario(self, usuario_id, senha):
        usuario = self.__usuarios.get(usuario_id)
        if usuario and usuario.verificar_senha(senha):
            return usuario
        return None
    def get_todos_ids(self):
        """Retorna uma lista com os IDs de todos os usuários cadastrados."""
        return list(self.__usuarios.keys())

    def buscar_locker(self, locker_id):
        return self.__lockers.get(locker_id)

    def buscar_lockers_disponiveis(self):
        disponiveis = [l for l in self.__lockers.values() if l.get_status() == "LIVRE"]
        return sorted(disponiveis, key=lambda x: x.get_id())

    def calcular_tempo_restante(self, locker):
        # (Mantenha a lógica anterior)
        if locker.get_status() != "OCUPADO" or not locker.get_tempo_limite(): return "N/A"
        tempo = locker.get_tempo_limite() - datetime.now()
        if tempo.total_seconds() <= 0: return "EXPIRADO"
        return f"{int(tempo.total_seconds() // 3600)}h {int((tempo.total_seconds() % 3600) // 60)}m"

    # --- NOVO MÉTODO DE RELATÓRIO ---
    def gerar_relatorio_txt(self):
        arquivo_relatorio = "Data/relatorio_sistema.txt"
        
        try:
            # Garante que a pasta Data existe
            pasta = os.path.dirname(self.__arquivo_dados)
            if pasta and not os.path.exists(pasta): os.makedirs(pasta)

            with open(arquivo_relatorio, 'w', encoding='utf-8') as f:
                f.write("=========================================\n")
                f.write(f"RELATÓRIO GERAL DO SISTEMA LOCKER\n")
                f.write(f"Data de Geração: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write("=========================================\n\n")

                # PARTE 1: STATUS DOS LOCKERS
                f.write(f"[STATUS ATUAL DOS LOCKERS] ({len(self.__lockers)} cadastrados)\n")
                f.write("-" * 50 + "\n")
                for locker in self.get_todos_lockers():
                    status = locker.get_status()
                    dono = ""
                    if status == "OCUPADO" and locker.get_reservado_por():
                        dono = f" | Reservado por: {locker.get_reservado_por().get_nome()}"
                    
                    f.write(f"ID {locker.get_id()} ({locker.get_tamanho()}) -> {status}{dono}\n")
                f.write("\n")

                # PARTE 2: HISTÓRICO DE USUÁRIOS
                f.write("[USUÁRIOS E HISTÓRICO]\n")
                f.write("-" * 50 + "\n")
                for usuario in self.__usuarios.values():
                    f.write(f"USUÁRIO: {usuario.get_nome()} (ID: {usuario.get_id()})\n")
                    f.write(f"   Tipo: {'Administrador' if usuario._Usuario__id in ['admin01'] else 'Comum'}\n") # Lógica simples para tipo
                    
                    # Lockers Atuais
                    if usuario.get_lockers_reservados():
                        ids = [str(l.get_id()) for l in usuario.get_lockers_reservados()]
                        f.write(f"   Em uso agora: Locker(s) {', '.join(ids)}\n")
                    else:
                        f.write(f"   Em uso agora: Nenhum\n")

                    # Histórico
                    if usuario.get_historico_reservas():
                        f.write("   Histórico Recente:\n")
                        for h in usuario.get_historico_reservas():
                            dt_res = h['data_reserva'].strftime('%d/%m %H:%M')
                            dt_lib = h['data_liberacao'].strftime('%d/%m %H:%M') if h['data_liberacao'] else "..."
                            f.write(f"      - Locker {h['locker_id']} ({h['status']}): {dt_res} até {dt_lib}\n")
                    else:
                        f.write("   Histórico: Vazio\n")
                    f.write("-" * 30 + "\n")
            
            return True, arquivo_relatorio
        except Exception as e:
            return False, str(e)

    def carregar_dados(self):
        # (Mantenha o código de carregar dados que você já tem)
        if not os.path.exists(self.__arquivo_dados): return False
        try:
            with open(self.__arquivo_dados, 'r', encoding='utf-8') as f:
                dados = json.load(f)
            # ... Lógica de reconstrução (igual ao anterior) ...
            # Para resumir aqui: Reconstrua Lockers e Usuários como fizemos antes
            # Se precisar, eu reenvio o bloco completo.
            
            # --- RECONSTRUÇÃO RESUMIDA PARA CONTEXTO ---
            for id_str, l_data in dados['lockers'].items():
                id_locker = int(id_str)
                tamanho = l_data['tamanho']
                if tamanho == "Pequeno": locker = LockerPequeno(id_locker)
                elif tamanho == "Médio": locker = LockerMedio(id_locker)
                else: locker = LockerGrande(id_locker)
                locker.set_status(l_data['status'])
                if l_data['data_reserva']: locker._Locker__data_reserva = datetime.fromisoformat(l_data['data_reserva'])
                if l_data['tempo_limite']: locker._Locker__tempo_limite = datetime.fromisoformat(l_data['tempo_limite'])
                self.__lockers[id_locker] = locker

            for u_id, u_data in dados['usuarios'].items():
                if u_data['tipo'] == 'admin': usuario = Administrador(u_data['nome'], u_id, u_data['senha'])
                else: usuario = Usuario(u_data['nome'], u_id, u_data['senha'])
                
                for h in u_data['historico_reservas']:
                    h['data_reserva'] = datetime.fromisoformat(h['data_reserva'])
                    if h['data_liberacao']: h['data_liberacao'] = datetime.fromisoformat(h['data_liberacao'])
                    usuario._Usuario__historico_reservas.append(h)
                
                for locker_id in u_data['lockers_reservados_ids']:
                    locker_obj = self.__lockers.get(int(locker_id))
                    if locker_obj:
                        usuario._Usuario__lockers_reservados.append(locker_obj)
                        locker_obj._Locker__reservado_por = usuario
                
                self.__usuarios[u_id] = usuario
            return True
        except Exception: return False

    def salvar_dados(self):
        # (Mantenha o salvar_dados com a criação de pasta que fizemos antes)
        try:
            dados = {'usuarios': {}, 'lockers': {}, 'ultima_atualizacao': datetime.now().isoformat()}
            pasta = os.path.dirname(self.__arquivo_dados)
            if pasta and not os.path.exists(pasta): os.makedirs(pasta)

            for user_id, usuario in self.__usuarios.items():
                dados['usuarios'][user_id] = {
                    'nome': usuario.get_nome(), 'senha': usuario.get_senha(),
                    'tipo': 'admin' if isinstance(usuario, Administrador) else 'usuario',
                    'lockers_reservados_ids': [l.get_id() for l in usuario.get_lockers_reservados()],
                    'historico_reservas': [{'locker_id': r['locker_id'], 'data_reserva': r['data_reserva'].isoformat(), 'data_liberacao': r.get('data_liberacao').isoformat() if r.get('data_liberacao') else None, 'tipo': r['tipo'], 'status': r['status']} for r in usuario.get_historico_reservas()]
                }
            for locker_id, locker in self.__lockers.items():
                dados['lockers'][str(locker_id)] = {
                    'tamanho': locker.get_tamanho(), 'status': locker.get_status(),
                    'reservado_por': locker.get_reservado_por().get_nome() if locker.get_reservado_por() else None,
                    'data_reserva': locker.get_data_reserva().isoformat() if locker.get_data_reserva() else None,
                    'tempo_limite': locker.get_tempo_limite().isoformat() if locker.get_tempo_limite() else None
                }
            with open(self.__arquivo_dados, 'w', encoding='utf-8') as f: json.dump(dados, f, indent=4, ensure_ascii=False)
        except Exception as e: print(f"Erro: {e}")
    
    def admin_redefinir_senha(self, user_id, nova_senha):
        usuario = self.__usuarios.get(user_id)
        if usuario:
            # Usa o setter que acabamos de criar
            usuario.set_senha(nova_senha)
            self.salvar_dados() # Persiste a mudança no arquivo
            return True
        else:
            return False