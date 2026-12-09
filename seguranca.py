from flask import session as sessao 

def exigir_login():
    if 'usuario_id' not in sessao:
        return {"erro" : "Por favor, efetue seu login."}, 401
    
    return None
    