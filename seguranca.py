from flask import session as sessao 

def exigir_login():
    if 'usuario_id' not in sessao:
        return {"erro" : "Por favor, efetue seu login."}, 401
    
    return None
    
def exigir_admin():
    erro = exigir_login()
   
    if erro:
        return erro
    
    if sessao['papel'] != 'admin':
            return{"erro" : "Por favor, apenas administradores tem acesso."}, 403
        
    return None
    
