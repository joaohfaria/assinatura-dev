# Academia Pulso · assinaturas

Sistema de assinatura mensal para uma academia fictícia. O aluno escolhe um plano, paga com cartão e é cobrado automaticamente todo mês. O dono da academia acompanha quem está em dia, quem está atrasado e quem cancelou.

> **Em construção.** A academia é fictícia e os pagamentos vão usar o Stripe em modo de teste: nenhum dinheiro de verdade.

## Andamento

- [x] Fase 0: estrutura, Flask, banco e pytest
- [x] Fase 1: cadastro, login, logout e `/api/me`, com testes
- [ ] Fase 2: planos *(em andamento: listagem pública e criar, editar e desativar pelo admin prontos; faltam os testes)*
- [ ] Fase 3: assinatura com pagamento simulado
- [ ] Fase 4: Stripe em modo de teste e webhooks
- [ ] Fase 5: front-end em React
- [ ] Fase 6: deploy

## O que o sistema vai fazer

**Aluno:** ver os planos, criar conta, assinar e pagar com cartão, acompanhar a assinatura e o histórico de pagamentos, e cancelar mantendo o acesso até o fim do mês pago.

**Administrador:** ver todos os assinantes e a situação de cada um, ver os pagamentos aprovados e recusados, e criar, editar e desativar planos.

**Sozinho:** receber os avisos do Stripe (pagamento aprovado, recusado, assinatura cancelada) e atualizar a situação da assinatura.

| Plano | O que inclui | Preço |
|-------|--------------|-------|
| Básico | Musculação | R$ 89/mês |
| Completo | Musculação e aulas coletivas | R$ 129/mês |
| Premium | Tudo do Completo e avaliação física mensal | R$ 169/mês |

O planejamento completo (regras, tabelas e rotas) está em [PLANEJAMENTO.md](PLANEJAMENTO.md).

## Tecnologias

| Parte | Tecnologia | Situação |
|-------|------------|----------|
| Back-end | Python e Flask, como API que devolve JSON | em uso |
| Banco | PostgreSQL (Neon) | em uso |
| Testes | pytest | em uso |
| Pagamentos | Stripe em modo de teste | fase 4 |
| Front-end | React com Vite | fase 5 |

## Rotas prontas

| Método | Rota | Quem pode | O que faz |
|--------|------|-----------|-----------|
| GET | `/api/saude` | qualquer um | confere se a API e o banco estão respondendo |
| POST | `/api/cadastro` | qualquer um | cria a conta de aluno |
| POST | `/api/login` | qualquer um | entra e guarda o usuário na sessão |
| POST | `/api/logout` | qualquer um | sai |
| GET | `/api/me` | logado | mostra quem está logado |
| GET | `/api/planos` | qualquer um | lista os planos ativos, do mais barato ao mais caro |
| POST | `/api/admin/planos` | admin | cria um plano |
| PUT | `/api/admin/planos/<id>` | admin | edita um plano |
| POST | `/api/admin/planos/<id>/desativar` | admin | tira o plano da vitrine sem apagar |

## Decisões técnicas

Decisões tomadas no planejamento e durante o desenvolvimento. Esta seção cresce conforme o projeto avança.

- **A assinatura só é ativada pelo aviso do Stripe (webhook), nunca pela página de sucesso.** Qualquer pessoa pode abrir o endereço da página de sucesso na mão. O aviso do Stripe chega com uma assinatura secreta que a API confere.
- **Cada aviso do Stripe é processado uma vez só.** O Stripe pode mandar o mesmo aviso mais de uma vez; a API guarda o código de cada um e ignora os repetidos, para não registrar um pagamento em dobro.
- **Dinheiro em centavos, como número inteiro.** R$ 89,00 é guardado como 8900. É como o Stripe trabalha, e número inteiro não tem problema de arredondamento.
- **Pagamento simulado antes do Stripe.** O ciclo inteiro da assinatura funciona e é testado primeiro sem depender de um serviço externo; depois o pagamento simulado é trocado pelo Stripe.
- **Flask só como API.** O back-end devolve apenas JSON e o React cuida das telas, o que separa as duas partes e permite testar a API sozinha.
- **Login com a mesma mensagem de erro para e-mail e senha.** Se a API dissesse "este e-mail não existe", qualquer pessoa poderia descobrir quem tem conta. Por isso as duas falhas respondem "E-mail ou senha inválidos."
- **E-mail padronizado em minúsculas.** O cadastro e o login transformam o e-mail antes de usar, para `Aluno@Teste.com` e `aluno@teste.com` serem a mesma conta.
- **Planos são desativados, nunca apagados.** As assinaturas vão apontar para os planos. Apagar um plano que alguém assina quebraria o histórico; desativado, ele só some da vitrine.
- **401 e 403 são respostas diferentes.** 401 quer dizer "faça login"; 403 quer dizer "você está logado, mas não tem permissão". As duas guardas ficam em `seguranca.py`, e a de administrador reaproveita a de login.
- **As regras de um plano válido ficam num lugar só.** A validação (nome, descrição e preço inteiro maior que zero) está em `validacoes.py` e é usada tanto para criar quanto para editar.

## Estrutura atual

```
assinatura-dev/
├── main.py              cria o app, as tabelas, o admin e registra as rotas
├── conexao.py           conexão com o PostgreSQL
├── database.py          criação das tabelas
├── admin.py             cria o administrador inicial a partir do .env
├── rotas_saude.py       GET /api/saude
├── rotas_auth.py        cadastro, login e logout
├── rotas_planos.py      GET /api/planos (público)
├── rotas_admin.py       criar, editar e desativar planos (admin)
├── seguranca.py         exigir_login() e exigir_admin()
├── validacoes.py        regras de um plano válido
├── tests/               testes com pytest
├── pytest.ini
├── requisicoes.http     pedidos prontos para testar a API (REST Client)
├── requirements.txt
├── .env.exemplo         variáveis necessárias (sem valores)
└── PLANEJAMENTO.md
```

## Como rodar

```bash
git clone https://github.com/joaohfaria/assinatura-dev.git
cd assinatura-dev
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.exemplo .env
```

Preencha os valores do `.env` e rode:

```bash
python main.py
```

Confira em `http://127.0.0.1:5000/api/saude`. A resposta deve ser `{"status": "ok", "banco": "ok"}`.

Para testar as outras rotas, abra o `requisicoes.http` no VS Code com a extensão REST Client e clique em **Send Request** acima de cada pedido. Os testes automáticos rodam com:

```bash
python -m pytest -v
```