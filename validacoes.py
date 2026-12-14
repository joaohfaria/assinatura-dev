def validar_plano(dados):
      
    nome = dados.get("nome")
    descricao = dados.get("descricao")
    preco_centavos = dados.get("preco_centavos")
    
    if not all([nome, descricao]):
        return "Preencha nome, descrição e preço."

    if not isinstance(preco_centavos, int) or preco_centavos <= 0:
        return "O preço precisa ser um número inteiro maior que zero, em centavos."

    return None
    
    