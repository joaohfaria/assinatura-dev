# Academia Pulso · assinaturas

Sistema de assinatura mensal para uma academia fictícia. O aluno escolhe um plano, paga com cartão e é cobrado automaticamente todo mês. O dono da academia acompanha quem está em dia, quem está atrasado e quem cancelou.

> **Em construção.** A academia é fictícia e os pagamentos vão usar o Stripe em modo de teste: nenhum dinheiro de verdade.

## Andamento

- [x] Fase 0: estrutura, Flask e rota de saúde
- [ ] Fase 1: cadastro, login e logout
- [ ] Fase 2: planos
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
| Banco | PostgreSQL (Neon) | fase 0 |
| Testes | pytest | fase 0 |
| Pagamentos | Stripe em modo de teste | fase 4 |
| Front-end | React com Vite | fase 5 |

## Decisões técnicas

Decisões tomadas no planejamento, antes de escrever o código. Esta seção cresce conforme o projeto avança.

- **A assinatura só é ativada pelo aviso do Stripe (webhook), nunca pela página de sucesso.** Qualquer pessoa pode abrir o endereço da página de sucesso na mão. O aviso do Stripe chega com uma assinatura secreta que a API confere.
- **Cada aviso do Stripe é processado uma vez só.** O Stripe pode mandar o mesmo aviso mais de uma vez; a API guarda o código de cada um e ignora os repetidos, para não registrar um pagamento em dobro.
- **Dinheiro em centavos, como número inteiro.** R$ 89,00 é guardado como 8900. É como o Stripe trabalha, e número inteiro não tem problema de arredondamento.
- **Pagamento simulado antes do Stripe.** O ciclo inteiro da assinatura funciona e é testado primeiro sem depender de um serviço externo; depois o pagamento simulado é trocado pelo Stripe.
- **Flask só como API.** O back-end devolve apenas JSON e o React cuida das telas, o que separa as duas partes e permite testar a API sozinha.

## Estrutura atual

```
assinatura-dev/
├── main.py            cria o app e registra as rotas
├── rotas_saude.py     GET /api/saude
├── requirements.txt
├── .env.exemplo       variáveis necessárias (sem valores)
└── PLANEJAMENTO.md
```

## Como rodar

```bash
git clone https://github.com/joaohfaria/assinatura-dev.git
cd assinatura-dev
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.exemplo .env
```

Preencha os valores do `.env` e rode:

```bash
python main.py
```

Confira em `http://127.0.0.1:5000/api/saude`. A resposta deve ser `{"status": "ok"}`.