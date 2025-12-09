from negocio.sistema_locker import SistemaLocker
from modelo.usuario import Administrador
from interface.menu import tela_bem_vindo, tela_cadastro, tela_login, menu_usuario, menu_admin, limpar_tela

def main():
    sistema = SistemaLocker()
    
    while True:
        limpar_tela()
        opcao = tela_bem_vindo()
        
        if opcao == "1": # Login
            usuario = tela_login(sistema)
            if usuario:
                if isinstance(usuario, Administrador):
                    menu_admin(sistema, usuario)
                else:
                    menu_usuario(sistema, usuario)
        
        elif opcao == "2": # Cadastro
            tela_cadastro(sistema)
            
        elif opcao == "3": # Sair
            print("Saindo do sistema...")
            break
            
        else:
            print("Opção inválida.")
            input("Enter...")

if __name__ == "__main__":
    main()