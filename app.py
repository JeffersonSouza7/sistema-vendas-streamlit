import streamlit as st
import sqlite3

st.title('Sistema de Vendas')


#TELA DE LOGIN

def login():
    st.title("Login")
    username = st.text_input("Usuário")
    password = st.text_input("Senha", type="password")
    if st.button("Entrar"):
        if username == "admin" and password == "admin":
            st.session_state["logado"] = True
            st.success("Login bem-sucedido!")
            st.rerun()
        else:
            st.error("Usuário ou senha inválidos.")

# Verifica se o usuário está logado

if "logado" not in st.session_state:    #Verifica se já existe uma variável chamada logado na sessão
    st.session_state["logado"] = False  #Se não existir, define que o usuário não está logado

if not st.session_state["logado"]:      #Se o usuário não está logado
    login()                             #mostra a tela de login
    st.stop()                           #impede o resto do código de rodar até que o login seja feito


#BANCO DE DADOS

def conectar():
    return sqlite3.connect("database.db")

#CRIANDO TABELA

def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS clientes(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    sexo TEXT,
                    email TEXT
                    )""")
    conexao.commit()
    conexao.close()

#INSERIR CLIENTE

def inserir_cliente(nome, sexo, email):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(""" INSERT INTO clientes (nome, sexo, email) VALUES (?, ?, ?)""", (nome, sexo, email))
    conexao.commit()
    conexao.close()

#LISTANDO CLIENTES

def listar_clientes():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()
    conexao.close()
    return clientes

#ATUALIZANDO TABELA CLIENTES

def atualizar_cliente(id, nome, sexo, email):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
                    UPDATE clientes SET nome=?, sexo=?, email=? WHERE id=?
                    """, (nome, sexo, email, id))
    conexao.commit()
    conexao.close()

#DELETANDO CLIENTE DA TABELA

def deletar_cliente(id):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("DELETE FROM clientes WHERE id=?", (id,))
    conexao.commit()
    conexao.close()

# FRONT-END -  AQUI COMEÇA O CÓDIGO COM STREAMLIT

criar_tabela() #Chamando a função
menu = ["Cadastrar","Listar / Editar / Excluir"]

escolha = st.sidebar.selectbox("Menu", menu)

#BOTÃO LOGOUT
if st.sidebar.button("Logout"):
    st.session_state['logado'] = False
    st.rerun()

#CADASTRAR
if escolha == "Cadastrar":
    st.subheader("Novo Cliente")

    with st.form(key="form_cliente"):
        nome = st.text_input("Nome", max_chars=100)
        sexo = st.selectbox("Sexo", ["Masculino", "Feminino", "Outro"])
        email = st.text_input("Email")
        submit = st.form_submit_button("Cadastrar")

        if submit:

            inserir_cliente(nome, sexo, email)
            st.success(f"Cliente {nome} cadastrado com sucesso!")

#LISTAR /EDITAR / EXCLUIR
elif escolha == "Listar / Editar / Excluir":
    st.subheader("Clientes Cadastrados")

    clientes = listar_clientes()
    if not clientes:
        st.info("Nenhum cliente cadastrado.")
    else:
        for c in clientes:
            with st.expander(f"{c[1]} - {c[2]}"):
                novo_nome = st.text_input(f"Nome - ID {c[0]}", value=c[1], key=f"nome{c[0]}")
                novo_sexo = st.selectbox("Sexo", ["Masculino", "Feminino", "Outro"], index=["Masculino", "Feminino", "Outro"].index(c[2]), key=f"sexo{c[0]}")
                novo_email = st.text_input("Email", value=c[3], key=f"email{c[0]}")

                col1, col2 = st.columns(2)
                if col1.button("Atualizar", key=f"update{c[0]}"):
                    atualizar_cliente(c[0], novo_nome, novo_sexo, novo_email)
                    st.success("Atualizado com sucesso.")
                    st.rerun()

                if col2.button("Excluir", key=f"delete{c[0]}"):
                    deletar_cliente(c[0])
                    st.warning("Cliente excluído.")
                    st.rerun()
