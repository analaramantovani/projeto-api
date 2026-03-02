import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def validacao_senha(senha: str):
    t_maiuscula = False
    t_minuscula = False
    t_numero = False
    t_caractere_especial = False
    t_oito = False

    if len(senha) >=8:
        t_oito = True

    for s in senha:
        if s.isupper():
            t_maiuscula = True
        if s.islower():
            t_minuscula = True
        if s.isdigit():
            t_numero = True
        if not s.isalnum():
            t_caractere_especial = True
    if t_maiuscula and t_minuscula and t_numero and t_caractere_especial and t_oito:
        return True

def enviando_email(destinatario, assunto, mensagem):
    user = 'analara.psmantovani@gmail.com'
    senha = 'dqqb ctln zjiz vqcs'

    msg = MIMEText(mensagem)
    msg['From'] = user
    msg['To'] = destinatario
    msg['Subject'] = assunto

    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(user, senha)
    server.send_message(msg)
    server.quit()
