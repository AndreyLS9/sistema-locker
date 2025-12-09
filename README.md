# 🔐 Sistema de Gerenciamento de Lockers (Web)

![Python](https://img.shields.io/badge/Python-3.12+-blue?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-green?style=for-the-badge&logo=flask&logoColor=white)
![Vercel](https://img.shields.io/badge/Deploy-Vercel-black?style=for-the-badge&logo=vercel&logoColor=white)

Um sistema completo de gestão de armários (lockers) escolares ou corporativos, desenvolvido com **Python/Flask** e estilizado com **Tailwind CSS**. O projeto implementa arquitetura MVC, controle de acesso e regras de negócio complexas.

---

## 🚀 Funcionalidades

### 👤 Painel do Usuário
- **Reserva Inteligente:** Visualização de lockers livres e reserva com um clique.
- **Regras de Negócio:**
  - Limite de **3 lockers** por usuário.
  - Prazos dinâmicos baseados no tamanho (Pequeno: 1h | Médio: 2h | Grande: 4h).
- **Feedback Visual:** Badges coloridas indicam o status e tamanho.
- **Devolução:** Sistema calcula automaticamente se houve atraso na entrega.

### 🔧 Painel do Administrador
- **Gestão Total:** Adicionar novos lockers ao sistema.
- **Controle de Manutenção:** Bloquear/Desbloquear lockers defeituosos.
- **Auditoria:** Visualização completa de quem está usando qual armário.
- **Segurança:** Redefinição de senha de usuários.
- **Relatórios:** Geração de logs em arquivo `.txt`.

---

## 🛠 Tecnologias

- **Back-end:** Python 3, Flask (Framework Web).
- **Front-end:** HTML5, Jinja2 (Template Engine), Tailwind CSS (CDN).
- **Persistência:** JSON (Armazenamento local de dados).
- **Testes:** Unittest (Cobertura de regras de negócio).

---

## 📦 Como Rodar Localmente

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/SEU-USUARIO/sistema-locker.git](https://github.com/SEU-USUARIO/sistema-locker.git)
   cd sistema-locker

   
