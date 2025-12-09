import unittest
import os
from modelo.usuario import Usuario, Administrador
from modelo.locker import LockerPequeno, LockerMedio, LockerGrande
from negocio.sistema_locker import SistemaLocker

class TestSistemaLocker(unittest.TestCase):

    def setUp(self):
        """
        Este método roda ANTES de cada teste.
        Ele cria um sistema 'limpo' para não misturar com seus dados reais.
        """
        self.arquivo_teste = "Data/dados_teste.json"
        # Inicializa o sistema apontando para um JSON de teste
        self.sistema = SistemaLocker(self.arquivo_teste)
        
        # Limpa os dicionários para começar do zero em cada teste
        self.sistema._SistemaLocker__usuarios = {}
        self.sistema._SistemaLocker__lockers = {}

        # Cria dados básicos para teste
        self.admin = Administrador("Admin Teste", "admin_t", "1234")
        self.user = Usuario("User Teste", "user_t", "senha1")
        
        # Adiciona manualmente ao sistema (simulando cadastro)
        self.sistema._SistemaLocker__usuarios["admin_t"] = self.admin
        self.sistema._SistemaLocker__usuarios["user_t"] = self.user

        # Cria alguns lockers
        self.l1 = LockerPequeno(101)
        self.l2 = LockerMedio(102)
        self.l3 = LockerGrande(103)
        self.l4 = LockerPequeno(104) # Extra para testar limite
        
        self.sistema.admin_adicionar_locker(self.l1)
        self.sistema.admin_adicionar_locker(self.l2)
        self.sistema.admin_adicionar_locker(self.l3)
        self.sistema.admin_adicionar_locker(self.l4)

    def tearDown(self):
        """Roda DEPOIS de cada teste para limpar a sujeira (apaga o JSON de teste)"""
        if os.path.exists(self.arquivo_teste):
            os.remove(self.arquivo_teste)

    # --- TESTES DE AUTENTICAÇÃO ---

    def test_login_sucesso(self):
        usuario_logado = self.sistema.autenticar_usuario("user_t", "senha1")
        self.assertIsNotNone(usuario_logado)
        self.assertEqual(usuario_logado.get_nome(), "User Teste")

    def test_login_falha(self):
        usuario_logado = self.sistema.autenticar_usuario("user_t", "senha_errada")
        self.assertIsNone(usuario_logado)

    # --- TESTES DE RESERVA ---

    def test_reserva_locker(self):
        # Tenta reservar o locker 101
        sucesso = self.user.reservar_locker(self.l1)
        self.assertTrue(sucesso)
        self.assertEqual(self.l1.get_status(), "OCUPADO")
        self.assertEqual(self.l1.get_reservado_por().get_id(), "user_t")

    def test_limite_3_lockers(self):
        # Reserva 3 lockers (deve funcionar)
        self.user.reservar_locker(self.l1)
        self.user.reservar_locker(self.l2)
        self.user.reservar_locker(self.l3)
        
        # Tenta reservar o 4º (deve falhar)
        sucesso_quarto = self.user.reservar_locker(self.l4)
        
        self.assertFalse(sucesso_quarto, "O sistema deveria bloquear a 4ª reserva")
        self.assertEqual(len(self.user.get_lockers_reservados()), 3)

    def test_reserva_locker_ocupado(self):
        # User reserva o L1
        self.user.reservar_locker(self.l1)
        
        # Outro usuário tenta reservar o mesmo L1
        user2 = Usuario("Outro", "user2", "123")
        sucesso = user2.reservar_locker(self.l1)
        
        self.assertFalse(sucesso)

    # --- TESTES DE ADMINISTRAÇÃO ---

    def test_manutencao(self):
        # Admin coloca L1 em manutenção
        self.admin.gerenciar_manutencao(self.sistema, 101)
        self.assertEqual(self.l1.get_status(), "MANUTENCAO")
        
        # User tenta reservar locker em manutenção
        sucesso = self.user.reservar_locker(self.l1)
        self.assertFalse(sucesso, "Não deve ser possível reservar locker em manutenção")

    def test_reset_senha(self):
        # Admin reseta a senha do user_t para "nova123"
        self.admin.redefinir_senha_usuario(self.sistema, "user_t", "nova123")
        
        # Tenta logar com a senha nova
        usuario_logado = self.sistema.autenticar_usuario("user_t", "nova123")
        self.assertIsNotNone(usuario_logado)
        
        # Tenta logar com a senha antiga (deve falhar)
        falha = self.sistema.autenticar_usuario("user_t", "senha1")
        self.assertIsNone(falha)

if __name__ == '__main__':
    unittest.main()