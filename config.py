import os.path

SECRET_KEY = 'chave_secreta_bemlinda'

DEBUG = True

DB_HOST = 'localhost'
DB_NAME = r'C:\Users\Aluno\Desktop\api-nova-main\Banco\ANALARA.FDB'

DB_USER = 'sysdba'
DB_PASSWORD = 'sysdba'

UPLOAD_FOLDER = os.path.abspath(os.path.dirname(__file__))