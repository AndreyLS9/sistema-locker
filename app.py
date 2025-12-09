from flask import Flask, render_template, request, redirect, url_for, session, flash
from negocio.sistema_locker import SistemaLocker
from modelo.usuario import Administrador
from modelo.locker import LockerPequeno, LockerMedio, LockerGrande

app = Flask(__name__)
app.secret_key = 'chave_super_secreta_locker'

sistema = SistemaLocker()

# =========================================
# ROTAS DE AUTENTICAÇÃO (LOGIN/LOGOUT)
# =========================================

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_id = request.form['user_id']
        senha = request.form['senha']
        
        usuario = sistema.autenticar_usuario(user_id, senha)
        
        if usuario:
            session['user_id'] = usuario.get_id()
            session['user_nome'] = usuario.get_nome()
            session['is_admin'] = isinstance(usuario, Administrador)
            
            if session['is_admin']:
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Usuário ou senha inválidos!', 'error')
            
    return render_template('login.html')

@app.route('/cadastro', methods=['POST'])
def cadastro():
    nome = request.form['nome']
    user_id = request.form['user_id']
    senha = request.form['senha']
    
    if sistema.cadastrar_usuario(nome, user_id, senha):
        flash('Cadastro realizado! Faça login.', 'success')
    else:
        flash('Erro: ID já existe.', 'error')
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# =========================================
# ROTAS DO USUÁRIO
# =========================================

# --- ROTA: RECUPERAR SENHA ---
# --- ROTA: RECUPERAR SENHA (COM DEBUG) ---
@app.route('/recuperar_senha', methods=['GET', 'POST'])
def recuperar_senha():
    if request.method == 'POST':
        # Pega o que foi digitado no campo
        email_ou_id = request.form.get('email')
        
        print(f"DEBUG: Tentando recuperar senha para: '{email_ou_id}'") # <--- OLHE NO TERMINAL
        
        # Tenta achar o usuário
        usuario = sistema._SistemaLocker__usuarios.get(email_ou_id)
        
        if usuario:
            print(f"DEBUG: Usuário encontrado! Redirecionando...") # <--- OLHE NO TERMINAL
            
            flash(f'Simulação: Link enviado! Redirecionando para redefinição...', 'success')
            
            # AQUI ESTÁ O PULO DO GATO: Redireciona para a rota de trocar senha
            return redirect(url_for('resetar_senha_confirmar', user_id=email_ou_id))
        else:
            print(f"DEBUG: Usuário NÃO encontrado na lista: {list(sistema._SistemaLocker__usuarios.keys())}") # <--- MOSTRA QUEM EXISTE
            flash('Usuário não encontrado no sistema.', 'error')
            
    return render_template('recuperar_senha.html')

# --- ROTA: CONFIRMAR REDEFINIÇÃO (A tela nova) ---
# --- ROTA: CONFIRMAR REDEFINIÇÃO (A tela nova) ---
@app.route('/resetar/<user_id>', methods=['GET', 'POST'])
def resetar_senha_confirmar(user_id):
    # Verifica se o usuário existe
    usuario = sistema._SistemaLocker__usuarios.get(user_id)
    
    if not usuario:
        flash('Usuário não encontrado ou link inválido.', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        nova_senha = request.form.get('new_password')
        confirmar_senha = request.form.get('confirm_password')
        
        if nova_senha != confirmar_senha:
            flash('As senhas não coincidem!', 'error')
        elif not nova_senha:
            flash('A senha não pode ser vazia.', 'error')
        else:
            # SUCESSO!
            usuario.set_senha(nova_senha)
            sistema.salvar_dados()
            flash('Senha alterada com sucesso! Faça login agora.', 'success')
            return redirect(url_for('login'))
            
    return render_template('nova_senha.html')

@app.route('/user/dashboard')
def user_dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    # Busca usuário e lockers
    usuario = sistema._SistemaLocker__usuarios.get(session['user_id'])
    disponiveis = sistema.buscar_lockers_disponiveis()
    
    return render_template('dashboard_user.html', 
                           usuario=usuario, 
                           lockers_disponiveis=disponiveis, 
                           sistema=sistema)

@app.route('/reservar/<int:locker_id>')
def reservar(locker_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    
    usuario = sistema._SistemaLocker__usuarios.get(session['user_id'])
    locker = sistema.buscar_locker(locker_id)
    
    if usuario and locker:
        if usuario.reservar_locker(locker):
            sistema.salvar_dados()
            flash(f'Locker {locker_id} reservado!', 'success')
        else:
            flash('Erro: Limite atingido ou locker indisponível.', 'error')
    
    return redirect(url_for('user_dashboard'))

@app.route('/liberar/<int:locker_id>')
def liberar(locker_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    
    usuario = sistema._SistemaLocker__usuarios.get(session['user_id'])
    locker = sistema.buscar_locker(locker_id)
    
    if usuario and locker:
        sucesso, msg = usuario.liberar_locker(locker) # Lembrando que agora retorna tupla
        if sucesso:
            sistema.salvar_dados()
            if msg:
                flash(msg, 'error') # Mostra atraso em vermelho
            else:
                flash(f'Locker {locker_id} devolvido.', 'success')
        else:
            flash('Erro ao devolver.', 'error')

    return redirect(url_for('user_dashboard'))

# --- ROTA: PERFIL (Troca de Senha Logado) ---
@app.route('/perfil', methods=['GET', 'POST'])
def perfil():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    usuario = sistema._SistemaLocker__usuarios.get(session['user_id'])
    
    if request.method == 'POST':
        senha_atual = request.form.get('senha_atual')
        nova_senha = request.form.get('nova_senha')
        confirmar_senha = request.form.get('confirmar_senha')
        
        # 1. Verifica se a senha atual está certa
        if not usuario.verificar_senha(senha_atual):
            flash('A senha atual está incorreta.', 'error')
        
        # 2. Verifica se as novas senhas batem
        elif nova_senha != confirmar_senha:
            flash('As novas senhas não coincidem.', 'error')
            
        # 3. Troca a senha
        else:
            usuario.set_senha(nova_senha)
            sistema.salvar_dados()
            flash('Senha alterada com sucesso!', 'success')
            
    return render_template('perfil.html', usuario=usuario)

# =========================================
# ROTAS DO ADMINISTRADOR (AQUI ESTAVA O ERRO)
# =========================================

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    
    lockers = sistema.get_todos_lockers()
    return render_template('dashboard_admin.html', lockers=lockers)

# --- ROTA QUE FALTAVA: ADICIONAR LOCKER ---
@app.route('/admin/add', methods=['POST'])
def add_locker():
    if not session.get('is_admin'): return redirect(url_for('login'))
    
    tamanho = request.form.get('tamanho')
    novo_id = sistema.gerar_proximo_id_locker()
    
    if tamanho == "Pequeno": locker = LockerPequeno(novo_id)
    elif tamanho == "Médio": locker = LockerMedio(novo_id)
    else: locker = LockerGrande(novo_id)
    
    sistema.admin_adicionar_locker(locker)
    flash(f'Locker {novo_id} adicionado!', 'success')
    return redirect(url_for('admin_dashboard'))

# --- ROTA QUE FALTAVA: MANUTENÇÃO ---
@app.route('/admin/manutencao/<int:locker_id>')
def toggle_manutencao(locker_id):
    if not session.get('is_admin'): return redirect(url_for('login'))
    
    # Precisamos de um objeto Admin para executar a ação
    # Vamos pegar o admin logado da sessão
    admin = sistema._SistemaLocker__usuarios.get(session['user_id'])
    
    if admin:
        admin.gerenciar_manutencao(sistema, locker_id)
        flash(f'Status do Locker {locker_id} alterado.', 'success')
    
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)