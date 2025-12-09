from datetime import datetime, timedelta

class Locker:
    def __init__(self, id_locker, tamanho):
        # Atributos agora são privados (__), conforme o novo modelo
        self.__id = id_locker
        self.__tamanho = tamanho
        self.__status = "LIVRE"      # LIVRE, OCUPADO, MANUTENCAO
        self.__reservado_por = None  # Objeto Usuario
        self.__data_reserva = None   # Novo: Data/Hora da reserva
        self.__tempo_limite = None   # Novo: Data/Hora limite para entrega

    # --- GETTERS E SETTERS (Novos métodos para acesso seguro) ---
    def get_id(self):
        return self.__id

    def get_tamanho(self):
        return self.__tamanho

    def get_status(self):
        return self.__status
    
    def set_status(self, status):
        self.__status = status

    def get_reservado_por(self):
        return self.__reservado_por

    def get_data_reserva(self):
        return self.__data_reserva

    def get_tempo_limite(self):
        return self.__tempo_limite

    # --- MÉTODOS DE LÓGICA ---

    def get_tempo_maximo(self):
        """Método padrão, deve ser sobrescrito pelas subclasses"""
        return 0 

    def reservar(self, usuario):
        if self.__status == "LIVRE":
            self.__status = "OCUPADO"
            self.__reservado_por = usuario
            
            # Nova Lógica Temporal
            self.__data_reserva = datetime.now()
            horas_maximas = self.get_tempo_maximo()
            self.__tempo_limite = self.__data_reserva + timedelta(hours=horas_maximas)
            
            # Formatação da hora para exibição
            hora_limite_str = self.__tempo_limite.strftime('%d/%m/%Y %H:%M:%S')

            # --- CORREÇÃO AQUI EMBAIXO (Adicionado .get_nome()) ---
            print(f"✔ Sucesso: Locker {self.__id} ({self.__tamanho}) reservado para {usuario.get_nome()}.")
            print(f"   🕒 Regra: {horas_maximas}h de uso. Devolver até: {hora_limite_str}")
            return True
            
        elif self.__status == "MANUTENCAO":
            print(f"❌ Erro: Locker {self.__id} está em manutenção.")
        else:
            print(f"❌ Erro: Locker {self.__id} já está ocupado.")
        return False

    def liberar(self):
        msg_atraso = None # Variável para guardar aviso

        if self.__status == "OCUPADO":
            # Verifica se está atrasado ANTES de limpar os dados
            agora = datetime.now()
            if self.__tempo_limite and agora > self.__tempo_limite:
                atraso = agora - self.__tempo_limite
                # Formata o atraso (ex: 0h 15m)
                horas = int(atraso.total_seconds() // 3600)
                minutos = int((atraso.total_seconds() % 3600) // 60)
                msg_atraso = f"⚠ DEVOLUÇÃO COM ATRASO de {horas}h {minutos}m!"

            print(f"ℹ Locker {self.__id} liberado (Pertencia a: {self.__reservado_por.get_nome()}).")
            
            # Limpa os dados
            self.__status = "LIVRE"
            self.__reservado_por = None
            self.__data_reserva = None
            self.__tempo_limite = None
            
            return True, msg_atraso # Retorna uma tupla (Sucesso, Mensagem)
        else:
            print(f"⚠ Aviso: Locker {self.__id} não estava ocupado.")
            return False, None

    def __str__(self):
        dono = f" [Reservado: {self.__reservado_por.nome}]" if self.__reservado_por else ""
        tempo = ""
        if self.__tempo_limite:
            tempo = f" | Expira: {self.__tempo_limite.strftime('%H:%M')}"
            
        return f"Locker {self.__id:03d} | Tipo: {self.__tamanho:<8} | Status: {self.__status}{dono}{tempo}"


# --- SUBCLASSES (Com regras de tempo) ---

class LockerPequeno(Locker):
    def __init__(self, id_locker):
        super().__init__(id_locker, "Pequeno")

    def get_tempo_maximo(self):
        return 1  # 1 Hora

    def reservar(self, usuario):
        # A lógica principal está na classe pai (super), aqui só retornamos o valor
        return super().reservar(usuario)

class LockerMedio(Locker):
    def __init__(self, id_locker):
        super().__init__(id_locker, "Médio")
    
    def get_tempo_maximo(self):
        return 2  # 2 Horas

    def reservar(self, usuario):
        return super().reservar(usuario)

class LockerGrande(Locker):
    def __init__(self, id_locker):
        super().__init__(id_locker, "Grande")

    def get_tempo_maximo(self):
        return 4  # 4 Horas

    def reservar(self, usuario):
        return super().reservar(usuario)