# Academia Pulso — planejamento

Sistema de assinatura mensal para uma academia fictícia. O aluno escolhe um plano, cadastra o cartão e é cobrado automaticamente todo mês. O dono da academia acompanha quem está em dia, quem está atrasado e quem cancelou.

Arquitetura: **Flask como API** (só devolve JSON) e **React** no front-end. Pagamentos pelo **Stripe em modo de teste**, sem dinheiro de verdade.

---

## 1. Quem usa

- **Aluno:** escolhe o plano, paga, acompanha a própria assinatura e cancela quando quiser.
- **Administrador:** o dono da academia. Vê os assinantes, os pagamentos e cuida dos planos.

## 2. Planos

Todos com cobrança **mensal e automática**. A diferença entre eles é o que incluem.

| Plano | O que inclui | Preço |
|-------|--------------|-------|
| Básico | Musculação | R$ 89/mês |
| Completo | Musculação e aulas coletivas | R$ 129/mês |
| Premium | Tudo do Completo e avaliação física todo mês | R$ 169/mês |

## 3. O que a primeira versão faz

**O aluno pode:**

- ver os planos sem estar logado;
- criar conta com nome, e-mail e senha;
- entrar e sair;
- assinar um plano e pagar com cartão;
- ver a própria assinatura: plano, situação e data da próxima cobrança;
- ver o histórico de pagamentos;
- cancelar, continuando com acesso até o fim do mês já pago.

**O administrador pode:**

- ver todos os assinantes, com a situação de cada um;
- ver os pagamentos recebidos e os recusados;
- criar, editar e desativar planos.

**O sistema faz sozinho:**

- recebe os avisos do Stripe (pagamento aprovado, pagamento recusado, assinatura cancelada) e atualiza a situação da assinatura.

## 4. O que fica de fora da primeira versão

- catraca e controle de entrada;
- ficha de treino;
- aplicativo de celular;
- cupom de desconto;
- troca de plano no meio do mês (exige cobrar a diferença proporcional);
- mais de uma unidade da academia;
- Pix e boleto (a primeira versão aceita só cartão);
- recuperação de senha por e-mail;
- nota fiscal.

## 5. Situações de uma assinatura

```
pendente ──(primeiro pagamento aprovado)──► ativa
ativa ──(cobrança do mês recusada)──► inadimplente
inadimplente ──(pagamento aprovado depois)──► ativa
ativa ──(aluno cancela)──► ativa até o fim do mês ──► cancelada
```

- **pendente:** o aluno começou a assinar, mas o pagamento ainda não foi confirmado.
- **ativa:** pagamento em dia.
- **inadimplente:** a cobrança do mês falhou. O Stripe tenta de novo por alguns dias.
- **cancelada:** acabou. Para voltar, o aluno assina de novo.

## 6. O fluxo do pagamento

1. O aluno escolhe um plano e clica em "Assinar".
2. O React chama a API (`POST /api/assinaturas/checkout`).
3. A API pede ao Stripe uma página de pagamento e devolve o link.
4. O aluno paga na página do Stripe, com um cartão de teste.
5. O Stripe manda o aluno de volta para a página de sucesso.
6. **Separado disso**, o Stripe avisa a API pelo webhook que o pagamento foi aprovado. **Só esse aviso ativa a assinatura.**
7. Todo mês, o Stripe cobra sozinho e avisa a API de novo: pagamento aprovado registra o pagamento e atualiza a próxima cobrança; pagamento recusado marca a assinatura como inadimplente.

**Regra de segurança:** a assinatura nunca é ativada pela página de sucesso, porque qualquer pessoa pode abrir esse endereço na mão. Quem ativa é o aviso do Stripe, que a API confere com uma assinatura secreta. É o mesmo princípio do primeiro projeto: não confiar no que vem do navegador.

**Regra de repetição:** o Stripe pode mandar o mesmo aviso mais de uma vez. A API guarda o código de cada aviso já processado e ignora os repetidos. Sem isso, um mesmo pagamento poderia ser registrado duas vezes.

## 7. Tabelas

```sql
usuarios
  id               chave primária
  nome             texto
  email            texto, único
  senha_hash       texto
  papel            'aluno' ou 'admin'
  criado_em        data e hora

planos
  id               chave primária
  nome             texto, único
  descricao        texto
  preco_centavos   número inteiro        -- R$ 89,00 vira 8900
  ativo            verdadeiro ou falso
  stripe_price_id  texto                 -- o mesmo plano, lá no Stripe

assinaturas
  id                      chave primária
  usuario_id              liga com usuarios
  plano_id                liga com planos
  status                  pendente, ativa, inadimplente ou cancelada
  proxima_cobranca        data
  cancela_no_fim_do_mes   verdadeiro ou falso
  stripe_subscription_id  texto, único
  criado_em               data e hora

pagamentos
  id                  chave primária
  assinatura_id       liga com assinaturas
  valor_centavos      número inteiro
  status              aprovado ou recusado
  pago_em             data e hora
  stripe_invoice_id   texto, único

avisos_stripe
  id               chave primária
  stripe_event_id  texto, único          -- impede processar o mesmo aviso duas vezes
  tipo             texto
  recebido_em      data e hora
```

Duas decisões que vale entender:

- **Dinheiro em centavos, como número inteiro.** É como o Stripe trabalha, e número inteiro não tem problema de arredondamento.
- **As tabelas se ligam.** Uma assinatura aponta para um usuário e para um plano. Para mostrar "João, plano Completo, ativa", a consulta junta as três tabelas com `JOIN`, que o primeiro projeto não usava.

## 8. Rotas da API

```
Públicas
  GET   /api/planos                        lista os planos ativos
  POST  /api/cadastro                      cria a conta de aluno
  POST  /api/login                         entra
  POST  /api/logout                        sai

Aluno logado
  GET   /api/me                            dados de quem está logado
  GET   /api/minha-assinatura              plano, situação e próxima cobrança
  GET   /api/meus-pagamentos               histórico
  POST  /api/assinaturas/checkout          começa a assinatura e devolve o link do Stripe
  POST  /api/assinaturas/cancelar          cancela no fim do mês

Administrador
  GET   /api/admin/assinantes              todos os assinantes e a situação
  GET   /api/admin/pagamentos              pagamentos aprovados e recusados
  POST  /api/admin/planos                  cria um plano
  PUT   /api/admin/planos/<id>             edita um plano
  POST  /api/admin/planos/<id>/desativar   desativa um plano

Stripe
  POST  /api/webhooks/stripe               recebe os avisos do Stripe
```

Login por sessão, como no primeiro projeto. O React vai rodar no mesmo endereço da API, o que evita configurações extras.

## 9. Fases

Cada fase termina com testes passando e commit.

| Fase | O que entrega |
|------|---------------|
| 0 | Repositório, estrutura de pastas, conexão com o banco, pytest e README |
| 1 | Cadastro, login, logout e `/api/me` |
| 2 | Planos: listagem pública e cadastro pelo administrador |
| 3 | Assinatura com pagamento **simulado**: o fluxo inteiro e as situações funcionando, sem o Stripe ainda |
| 4 | **Stripe em modo de teste:** página de pagamento, cobrança mensal automática e webhooks |
| 5 | Front-end em React: página de planos, cadastro, "minha assinatura" e painel do administrador |
| 6 | Deploy e README com as decisões técnicas |

A fase 3 existe para o sistema funcionar de ponta a ponta antes de depender de um serviço externo. Na fase 4, o pagamento simulado é trocado pelo Stripe, com a cobrança mensal de verdade.

O estudo de JavaScript e React acontece em paralelo às fases 1 a 4, para o front-end começar na fase 5.
