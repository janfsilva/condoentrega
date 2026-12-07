# 📦 CondoEntrega

**Controle de encomendas para condomínios, da chegada à retirada.**

O CondoEntrega é um sistema web criado para facilitar o trabalho dos profissionais de portaria. A proposta nasceu da minha experiência na área de gestão predial e da necessidade de organizar os registros de encomendas, reduzir a dependência de anotações manuais e facilitar a consulta das entregas aos moradores.

O projeto faz parte da disciplina **Projeto de Software**, do curso superior de Tecnologia em Análise e Desenvolvimento de Sistemas da Cruzeiro do Sul Virtual. Além de atender à atividade acadêmica, é uma oportunidade de aplicar conhecimentos de programação, banco de dados, arquitetura de software, segurança e DevOps em uma situação real.

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask 3.1](https://img.shields.io/badge/Flask-3.1-000000?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Banco%20de%20dados-003B57?logo=sqlite)
![Status](https://img.shields.io/badge/Status-MVP%20em%20desenvolvimento-DAA520)

> **Status:** implementação inicial disponível na branch [feat/mvp](https://github.com/janfsilva/condoentrega/tree/feat/mvp), com revisão por meio do [Pull Request #1](https://github.com/janfsilva/condoentrega/pull/1). Consulte as [execuções de integração contínua](https://github.com/janfsilva/condoentrega/actions) para acompanhar os resultados. A aplicação é destinada a demonstração acadêmica, não a uso em produção.

## 🎯 Objetivos

- Digitalizar o registro de recebimento e retirada de encomendas.
- Facilitar a localização de entregas pendentes por apartamento.
- Manter um histórico com data, horário e funcionário responsável pelas operações.
- Oferecer uma interface simples e adaptável a diferentes tamanhos de tela.
- Aplicar na prática os conceitos estudados durante a graduação.

## ✨ Funcionalidades

| Requisito | Funcionalidade | Implementação inicial |
| --- | --- | --- |
| RF01 | Autenticação | Acesso por usuário e senha e encerramento da sessão |
| RF02 | Cadastro | Apartamento, destinatário, código de rastreamento opcional e registro automático de recebimento |
| RF03 | Consulta | Pesquisa por apartamento e filtro de situação |
| RF04 | Retirada | Confirmação de entrega, registro de data e funcionário e bloqueio de retirada duplicada |
| RF05 | Histórico | Consulta de encomendas pendentes e retiradas |
| RF06 | Relatórios por período | Planejado para evolução futura |

As três interfaces principais são: login, cadastro e consulta com confirmação de retirada.

## 🏗️ Arquitetura

O projeto utiliza uma arquitetura monolítica organizada em três camadas. Essa escolha facilita o desenvolvimento individual, a manutenção e a evolução incremental do sistema.

```mermaid
flowchart TD
    U[Porteiro] --> A[Apresentação: HTML, CSS e JavaScript]
    A --> B[Aplicação Flask e regras de negócio]
    B --> C[Acesso aos dados com sqlite3]
    C --> D[(SQLite)]
```

O banco de dados contém três entidades principais: apartamento, usuário e encomenda, além de uma tabela auxiliar de tentativas de autenticação. Cada encomenda está vinculada à sua unidade de destino e aos funcionários responsáveis pelas operações.

## 🛠️ Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| Python 3.12 | Desenvolvimento das regras e rotas |
| Flask 3.1 | Aplicação web |
| HTML, CSS e JavaScript | Interface e interação |
| SQLite / sqlite3 | Persistência dos registros |
| Werkzeug | Hash de senhas com scrypt |
| Waitress | Execução local da aplicação WSGI |
| Pytest | Testes automatizados |
| Git e GitHub | Controle de versão e revisão |
| GitHub Actions | Integração contínua |

## 📁 Estrutura do projeto

```text
condoentrega/
├── condoentrega/
│   ├── __init__.py
│   ├── web.py               # Rotas, autenticação e aplicação Flask
│   ├── services.py          # Regras de negócio
│   ├── db.py                # Estrutura e acesso ao SQLite
│   ├── templates/           # Interfaces HTML
│   └── static/              # CSS e JavaScript
├── tests/
│   └── test_mvp.py
├── docs/
│   └── validacao.md
├── .github/workflows/ci.yml
├── .gitignore
├── requirements.txt
└── README.md
```

## 🚀 Como executar

Pré-requisitos: Git e Python 3.12 instalados. Enquanto a implementação estiver em revisão, utilize a branch feat/mvp.

### Windows (PowerShell)

```powershell
git clone -b feat/mvp https://github.com/janfsilva/condoentrega.git
cd condoentrega
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:CONDO_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app condoentrega:create_app iniciar
waitress-serve --listen=127.0.0.1:8000 --call condoentrega:create_app
```

### Linux / macOS

```bash
git clone -b feat/mvp https://github.com/janfsilva/condoentrega.git
cd condoentrega
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export CONDO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python -m flask --app condoentrega:create_app iniciar
waitress-serve --listen=127.0.0.1:8000 --call condoentrega:create_app
```

Abra **http://127.0.0.1:8000** no navegador.

O comando iniciar solicita a criação de um usuário e de uma senha com pelo menos 12 caracteres e cadastra quatro apartamentos fictícios: 101, 102, 201 e 202. Execute essa inicialização uma vez por usuário novo. Não há credenciais reais pré-configuradas. Para preservar sessões entre reinícios, mantenha uma chave de aplicação estável em uma configuração local protegida.

## 🧪 Testes e integração contínua

```bash
python -m pytest -v
```

A suíte inicial verifica cadastro inválido, retirada única, fluxo integrado de autenticação e encomendas, senha incorreta, proteção CSRF e escape de HTML.

A integração contínua executa a compilação do código Python e os testes automatizados no GitHub Actions. A [execução nº 4](https://github.com/janfsilva/condoentrega/actions/runs/47747615696) foi concluída com sucesso na versão inicial. Alterações posteriores precisam de novas verificações.

## 🔒 Segurança e acessibilidade

A implementação inicial utiliza senhas protegidas por hash scrypt, consultas SQL parametrizadas, sessões autenticadas, tokens CSRF, limitação de tentativas de login e escape de conteúdo nos templates. O arquivo de banco de dados e configurações locais não devem ser publicados.

A interface utiliza rótulos nos formulários, foco visível, layout responsivo e identificação textual dos estados das encomendas. A conformidade integral com os critérios de acessibilidade ainda precisa ser validada.

Para uso pela rede, será necessário configurar HTTPS, cookies seguros, backups, gestão de segredos e revisar os controles de acesso. Não utilize informações reais de moradores ou funcionários na demonstração.

## 🌱 Impacto e ODS

O projeto se relaciona ao ODS 9 — Indústria, Inovação e Infraestrutura — ao propor a digitalização de uma atividade cotidiana da portaria. O objetivo é contribuir localmente para a organização do trabalho e a adoção de soluções tecnológicas acessíveis.

## 🗺️ Próximas etapas

- [x] Levantamento do problema e planejamento do MVP.
- [x] Modelagem de dados e arquitetura.
- [x] Implementação inicial das três interfaces.
- [x] Configuração dos testes automatizados e CI.
- [ ] Completar o registro do nome do retirante e a gestão de usuários ativos.
- [ ] Alinhar a expiração de sessão à meta acadêmica de 15 minutos.
- [ ] Revisar o código e integrar o Pull Request à branch principal.
- [ ] Medir desempenho e acessibilidade nas condições planejadas.
- [ ] Realizar duas rodadas de validação com representantes da portaria.
- [ ] Incorporar melhorias identificadas durante a validação.
- [ ] Avaliar relatórios, notificações e paginação do histórico.

A listagem atual apresenta até 200 registros recentes. Os testes presenciais e a avaliação de desempenho não foram concluídos. O [roteiro de validação](https://github.com/janfsilva/condoentrega/blob/feat/mvp/docs/validacao.md) apresenta os critérios e procedimentos previstos.

## 👨‍💻 Autor

**Janailson Francisco da Silva**

Estudante de Análise e Desenvolvimento de Sistemas e profissional de gestão predial, com interesse em desenvolvimento de software e aplicação da tecnologia na solução de problemas reais.

[Perfil no GitHub](https://github.com/janfsilva)

---

*CondoEntrega — tecnologia aplicada à rotina da portaria.*
