# Palavreiro 📒

Caderno de vocabulário para quem estuda idiomas. Cada pessoa se cadastra, registra suas palavras (termo original, tradução, frase de exemplo e idioma) e só enxerga o que é seu. Há busca (no termo e na tradução) e filtro por idioma. Cada pessoa cadastra os próprios idiomas antes de adicionar palavras.

Feito com Python 3.12+ e Django 6.1, usando a autenticação nativa (`django.contrib.auth`).

## Rodando localmente

```bash
# 1. Ambiente virtual e dependências
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configuração (copie e ajuste o .env)
cp .env.example .env              # Windows: copy .env.example .env

# 3. Banco de dados e servidor
python manage.py migrate
python manage.py createsuperuser  # opcional, para o /admin
python manage.py runserver
```

Acesse http://127.0.0.1:8000/. O arquivo `.env` não vai para o Git.

### Variáveis de ambiente

| Variável | Para que serve |
|---|---|
| `SECRET_KEY` | Chave secreta do Django (obrigatória quando `DEBUG` é falso) |
| `DEBUG` | `True` só em desenvolvimento; o padrão é falso |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula |
| `CSRF_TRUSTED_ORIGINS` | Origens HTTPS confiáveis em produção, ex.: `https://seuusuario.pythonanywhere.com` |
| `DATABASE_URL` | Opcional. Sem ela, usa SQLite (`db.sqlite3`) |

Gerar uma `SECRET_KEY`:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

### Trocar para PostgreSQL

Instale o driver (`pip install "psycopg[binary]"`) e defina no `.env`:

```
DATABASE_URL=postgres://usuario:senha@localhost:5432/palavreiro
```

Depois rode `python manage.py migrate`. Nenhuma alteração de código é necessária.

## Testes

```bash
python manage.py test
```

Cobrem cadastro/login/logout, CRUD, busca e filtro e, principalmente, o isolamento: um usuário não vê, edita nem exclui palavras de outro (recebe 404).

## Estrutura

```
palavreiro/    configurações, urls
contas/        cadastro (login/logout vêm do django.contrib.auth)
vocabulario/   modelos Idioma e Palavra, views, forms, testes
templates/     base.html e telas de login/cadastro
static/css/    estilos
```

## Deploy no PythonAnywhere

1. Em um console Bash do PythonAnywhere, clone o projeto e crie o ambiente virtual (use a mesma versão de Python do site, 3.12 ou superior):
   ```bash
   git clone https://github.com/SEU_USUARIO_GITHUB/Palavreiro.git
   cd Palavreiro
   mkvirtualenv palavreiro --python=python3.13
   pip install -r requirements.txt
   ```
2. Crie o `.env` em `~/Palavreiro/.env`:
   ```
   SECRET_KEY=<chave gerada>
   DEBUG=False
   ALLOWED_HOSTS=seuusuario.pythonanywhere.com
   CSRF_TRUSTED_ORIGINS=https://seuusuario.pythonanywhere.com
   ```
3. Prepare o banco e os arquivos estáticos:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py createsuperuser
   ```
4. Na aba **Web**, crie um app *Manual configuration* com a mesma versão de Python e configure:
   - **Virtualenv:** `/home/seuusuario/.virtualenvs/palavreiro`
   - **Source/Working directory:** `/home/seuusuario/Palavreiro`
   - **Static files:** URL `/static/` → diretório `/home/seuusuario/Palavreiro/staticfiles`
5. No arquivo WSGI (link na aba Web), deixe apenas:
   ```python
   import os, sys
   path = '/home/seuusuario/Palavreiro'
   if path not in sys.path:
       sys.path.insert(0, path)
   os.environ['DJANGO_SETTINGS_MODULE'] = 'palavreiro.settings'
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
   O `.env` é lido automaticamente pelo `settings.py`.
6. Clique em **Reload**. Para atualizar depois: `git pull`, `migrate`, `collectstatic` e **Reload**.

Com `DEBUG=False` o site força HTTPS e cookies seguros; o PythonAnywhere já serve HTTPS em `*.pythonanywhere.com`.
