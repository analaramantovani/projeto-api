import os

from flask import jsonify, request, Response
from main import app, con
from funcao import validacao_senha
from flask_bcrypt import check_password_hash, generate_password_hash
from fpdf import FPDF
from flask import send_file
import pygal
import threading
from funcao import enviando_email




if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])


@app.route('/livro', methods=['GET'])
def livro():
    try:
        cursor = con.cursor()
        cursor.execute("SELECT id_livros, nome, autor, ano_publicacao FROM livros")
        livros = cursor.fetchall()
        livros_list = []
        for livro in livros:
            livros_list.append({
                'id_livros':livro[0]
                , 'nome':livro[1]
                ,'autor':livro[2]
                ,'ano_publicacao':livro[3]
            })
        return jsonify(mensagem='Lista de livros', livros=livros_list)
    except Exception as e:
        return jsonify(mensagem=f"Erro ao consultar banco de dados: {e}"), 500
    finally:
        cursor.close()


@app.route('/criar_livro', methods=['POST'])
def criar_livro():
    try:
        nome = request.form.get('nome')
        autor = request.form.get('autor')
        ano_publicacao = request.form.get('ano_publicacao')
        imagem = request.files.get('imagem')

        cur = con.cursor()

        cur.execute("SELECT 1 FROM livros WHERE nome = ?", (nome,))
        if cur.fetchone():
            return jsonify({"error":"Livro já existe."}), 400
        cur.execute("INSERT INTO livros (nome, autor, ano_publicacao) VALUES (?, ?, ?) returning id_livros",
                    (nome, autor, ano_publicacao))
        codigo_livro = cur.fetchone()[0]
        con.commit()

        caminho_imagem = None
        if imagem:
            nome_imagem = f"{codigo_livro}.jpg"
            caminho_imagem_destino = os.path.join(app.config['UPLOAD_FOLDER'], "Livros")
            os.makedirs(caminho_imagem_destino, exist_ok=True)
            caminho_imagem = os.path.join(caminho_imagem_destino, nome_imagem)
            imagem.save(caminho_imagem)

        return jsonify({
            'mensagem': 'Sucesso ao cadastrar livro',
            'livro': {
                'nome': nome,
                'autor': autor,
                'ano_publicacao': ano_publicacao,
                'imagem': caminho_imagem
            }
        }), 201
    except Exception as e:
        return jsonify({"mensagem":"Erro ao cadastrar livro"}), 500
    finally:
        cur.close()


@app.route('/editar_livros/<int:id>', methods=['PUT'])
def editar_livros(id):

    cur = con.cursor()
    cur.execute("""select id_livros, nome, autor, ano_publicacao 
                    from livros 
                    where id_livros = ?""", (id, ))
    tem_livro = cur.fetchone()
    if not tem_livro:
        cur.close()
        return jsonify({"error": "Livro não encontrado!"}), 404
    data = request.get_json()
    nome = data.get('nome')
    autor = data.get('autor')
    ano_publicacao = data.get('ano_publicacao')

    cur.execute("""update livros set nome =?, autor =?, ano_publicacao =?
                    where id_livros = ?""", (nome, autor, ano_publicacao, id))
    con.commit()
    cur.close()

    return jsonify({"message": "Livro editado com sucesso!",
                    'livros':
                        {'id_livros': id,
                         'nome': nome,
                         'autor': autor,
                         'ano_publicacao': ano_publicacao
                         }
                    })

@app.route('/deletar_livros/<int:id>', methods=['DELETE'])
def deletar_livros(id):
    cur = con.cursor()
    cur.execute("select 1 from livros where id_livros = ?", (id,))
    if not cur.fetchone():
        cur.close
        return jsonify({"error": "Livro não encontrado"}), 404

    cur.execute("delete from livros where id_livros = ?", (id,))
    con.commit()
    cur.close

    return jsonify(
        {"message": "Livro excluído com muito sucesso",
         'id_livros': id}
    )


@app.route('/usuarios', methods=['GET'])
def usuarios():
    try:
        cursor = con.cursor()
        cursor.execute("SELECT id_usuario, nome, email, senha FROM usuarios")
        usuarios = cursor.fetchall()
        usuarios_list = []
        for usuario in usuarios:
            usuarios_list.append({
                'id_usuario':usuario[0]
                , 'nome':usuario[1]
                ,'email': usuario[2]
                ,'senha':usuario[3]
            })
        return jsonify(mensagem='Lista de usuarios', livros=usuarios_list)
    except Exception as e:
        return jsonify(mensagem=f"Erro ao consultar banco de dados: {e}"), 500
    finally:
        cursor.close()


@app.route('/criar_usuario', methods=['POST'])
def criar_usuario():
        dados = request.get_json()

        nome = dados.get('nome')
        email = dados.get('email')
        senha = dados.get('senha')


        try:

            cur = con.cursor()
            cur.execute("SELECT 1 FROM usuarios WHERE email = ?", (email,))
            if cur.fetchone():
                return jsonify({"error":"Usuário já existe."}), 400

            if not validacao_senha(senha):
                return jsonify({"error": "Senha deve conter pelo menos 8 caracteres, incluindo letras maiúsculas, minúsculas, números e caracteres especiais."}), 400

            senha_hash = generate_password_hash(senha).decode('utf-8')

            cur.execute("INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
                        (nome, email, senha_hash))
            con.commit()
            return jsonify({
                'mensagem': "Sucesso ao cadastrar usuário",
                'usuarios': {
                    'nome': nome,
                    'email': email,
                    'senha': senha
                }
            }), 201
        except Exception as e:
            return jsonify(mensagem=f"Erro ao cadastrar usuario: {e}"), 500
        finally:
            cur.close()

@app.route('/editar_usuarios/<int:id>', methods=['PUT'])
def editar_usuarios(id):

    cur = con.cursor()
    cur.execute("""select id_usuario, nome, email, senha 
                    from usuarios 
                    where id_usuario = ?""", (id, ))
    tem_usuario = cur.fetchone()
    if not tem_usuario:
        cur.close()
        return jsonify({"error": "Usuário não encontrado!"}), 404
    data = request.get_json()
    nome = data.get('nome')
    email = data.get('email')
    senha = data.get('senha', tem_usuario[3])

    cur.execute("""update usuarios set nome =?, email =?, senha =?
                    where id_usuario = ?""", (nome, email, senha, id))
    con.commit()
    cur.close()

    return jsonify({"message": "Usuário editado com sucesso!",
                    'usuarios':
                        {'id_usuario': id,
                         'nome': nome,
                         'email': email,
                         'senha': senha
                         }
                    })

@app.route('/deletar_usuario/<int:id>', methods=['DELETE'])
def deletar_usuario(id):
    cur = con.cursor()
    cur.execute("select 1 from usuarios where id_usuario = ?", (id,))
    if not cur.fetchone():
        cur.close
        return jsonify({"error": "Usuário não encontrado"}), 404

    cur.execute("delete from usuarios where id_usuario = ?", (id,))
    con.commit()
    cur.close

    return jsonify(
        {"message": "Usuário excluído com muito sucesso",
         'id_usuario': id}
    )

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email')
    senha = data.get('senha')

    try:
        cur = con.cursor()
        cur.execute("select id_usuario, nome, email, senha from usuarios where email = ? ", (email,))
        usuario = cur.fetchone()
        if usuario:
            if check_password_hash(usuario[3], senha):
                return jsonify({"message": "Login realizado com sucesso!"})
            return jsonify({"error": "dados incorretos!"})
        return jsonify({"error": "dados incorretos!"})
    except Exception as e:
        return jsonify({"mensagem":f"Erro ao realizar login: {e}"})
    finally:
        cur.close()

@app.route('/gerar_pdf', methods=['GET'])
def gerar_pdf():
        cur = con.cursor()
        cur.execute("select id_livros, nome, autor, ano_publicacao from livros")
        livros = cur.fetchall()
        cur.close()

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Arial", style='B', size=16)
        pdf.cell(200, 10, "Relatorio de Livros", ln=True, align='C')

        pdf.ln(5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)

        pdf.set_font("Arial", size=12)
        for livro in livros:
            pdf.cell(200, 10, f"ID: {livro[0]} - {livro[1]} - {livro[2]} - {livro[3]}", ln=True)

        contador_livros = len(livros)
        pdf.ln(10)
        pdf.set_font("Arial", style='B', size=12)
        pdf.cell(200, 10, f"Total de livros cadastrados: {contador_livros}", ln=True, align='C')

        pdf_path = "relatorio_livros.pdf"
        pdf.output(pdf_path)
        return send_file(pdf_path, as_attachment=True, mimetype='application/pdf')

@app.route('/gerar_pdf_usuario', methods=['GET'])
def gerar_pdf_usuario():
        cur = con.cursor()
        cur.execute("select id_usuario, nome, email from usuarios")
        usuarios = cur.fetchall()
        cur.close()

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Arial", style='B', size=16)
        pdf.cell(200, 10, "Relatorio de usuários", ln=True, align='C')

        pdf.ln(5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        pdf.set_font("Arial", size=12)
        for usuario in usuarios:
            pdf.cell(200, 10, f"ID: {usuario[0]} - {usuario[1]} - {usuario[2]}", ln=True)

        contador_usuarios = len(usuarios)
        pdf.ln(10)
        pdf.set_font("Arial", style='B', size=12)
        pdf.cell(200, 10, f"Total de usuários cadastrados: {contador_usuarios}", ln=True, align='C')

        pdf_path = "relatorio_usuarios.pdf"
        pdf.output(pdf_path)
        return send_file(pdf_path, as_attachment=True, mimetype='application/pdf')

@app.route('/grafico' , methods=['GET'])
def grafico():
    cur = con.cursor()
    cur.execute("""select ano_publicacao, count(*)
                    from livros
                    group by ano_publicacao
                    order by ano_publicacao
    """)
    resultado = cur.fetchall()
    cur.close()

    grafico = pygal.Bar()
    grafico.title = "Quantidade de livros por ano"
    for g in resultado:
        grafico.add(str(g[0]), g[1])
    return Response(grafico.render(), mimetype='image/svg+xml')

@app.route('/enviar_email', methods=['GET'])
def enviar_email():
    dados = request.json
    assunto = dados.get('subject')
    mensagem = dados.get('mensagem')
    destinatario = dados.get('to')

    thread = threading.Thread(target=enviando_email, args=(destinatario, assunto, mensagem))
    thread.start()

    return jsonify({'mensagem': "Email enviado com sucesso"})





