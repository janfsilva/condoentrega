# CondoEntrega

Projeto acadêmico de Análise e Desenvolvimento de Sistemas. Sistema web para registrar, consultar e confirmar a retirada de encomendas na portaria de um condomínio.

## Funcionalidades
- RF01: acesso autenticado.
- RF02: cadastro de encomendas por apartamento.
- RF03: consulta de encomendas.
- RF04: confirmação de retirada, sem duplicidade.
- RF05: consulta do histórico por situação.

Arquitetura monolítica em três camadas: interface HTML/CSS/JavaScript e rotas Flask, regras em services.py, persistência SQLite em db.py. Python 3.12 e Flask 3.1.

## Executar no Windows (PowerShell)

```powershell
git clone https://github.com/janfsilva/condoentrega.git
cd condoentrega
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:CONDO_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app condoentrega:create_app iniciar
waitress-serve --listen=127.0.0.1:8000 --call condoentrega:create_app
```

Abra http://127.0.0.1:8000. O comando iniciar solicita usuário e senha de demonstração (mínimo de 12 caracteres) e cadastra quatro apartamentos fictícios. Use somente dados fictícios. A chave fica fora do código; mantenha-a em configuração segura caso precise preservar sessões entre reinícios. No Linux/macOS, use python3.12, source .venv/bin/activate e export CONDO_SECRET_KEY.

## Testes e integração contínua

```sh
python -m pytest -v
```

O GitHub Actions compila os arquivos Python e executa os testes a cada alteração nas branches previstas e pull requests para main. Veja a aba Actions para resultados reais.

## Segurança, acessibilidade e limites
Senhas com scrypt e salt, consultas parametrizadas, sessão autenticada, CSRF, escape de HTML, limite de tentativas de login e foco visível. A versão inicial roda localmente e não exige hospedagem paga. Para acesso remoto futuro, configurar HTTPS, cookies seguros (CONDO_HTTPS=1), gestão de segredos, revisão de segurança e backups. Não publicar o banco, credenciais ou dados de terceiros.

A listagem exibe até 200 registros recentes; paginação e migração para PostgreSQL poderão ser avaliadas futuramente. A validação de acessibilidade, desempenho e usabilidade precisa ser executada e registrada, não está comprovada apenas pelo código. Consulte [roteiro de validação](docs/validacao.md).

