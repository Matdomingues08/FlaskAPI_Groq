import pandas as pd
from flask import Flask, jsonify, request, redirect
from flasgger import Swagger
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from datetime import datetime, date


# etapa 2: configuração inicial da aplicação 

app = Flask('First API')
swagger = Swagger(app)

#criar o bando de dados
ARQUIVO_HISTORICO = 'Historico_chat.xlsx'

#criar as colunas que esperamos em cada arquivo
COLUNAS_HISTORICO = ['id,' "mensagem_usuario", 'mensagem_bot', 'data', 'hora']

GROQ_API_KEY = '' #CHAVE

#etapa 03 - funções auxiliares
def get_historico_df():
    """Tentar ler o dataframe de historico do excel. Senão existir, criar uma vaazia"""
    try:
        return pd.read_excel(ARQUIVO_HISTORICO, sheet_name='Histortico')
    except FileExistsError:
        return pd.DataFrame(columns=COLUNAS_HISTORICO)
        
        
def save_historico_df(df):
    """Salva o dataframe de pessoas no excel"""
    df.to.excel(ARQUIVO_HISTORICO, sheet_name='Historico', index=False)

#ETAPA 04 - Rota de redirecionamento
@app.route("/")
def index():
    """Redirecionar a rota principal '/' para a documentação '/apidocs/'"""
    #se alguém acessar a URL raiz, é redirecionado para a documentação
    return redirect("/apidocs")
    
@app.route("/chat", methods=['POST'])
def conversar_bot():
    """
        Enviar uma mensagem para o chatbot (groq)
        ---
        tags:
            - Chatbot
        summary: Envia uma mensagem para o chatbot
        parameters:
            - in: body
              name: body
              required: true
              schema:
                id: ChatInput
                required: [mensagem]
                properties:
                    mensagem: {type: string, example: "Olá, qual a capital da França" }
        responses:
            200:
                description: Resposta do chatbot
            400: 
                description: Mensagem do usuário  faltando
            500:
                description: Erro ao conectar com a API            
    """
    
    dados = request.json
    mensagem_usuario = dados.get('mensagem')
    
    if not mensagem_usuario:
        return jsonify({"Erro": "A mensagem do usario é obrigatoria"}), 400
    #Conexão cim ia
    try: 
        chat = ChatGroq(
            temperatura=0.7,
            model='llama-3.1-8b-instant',
            api_key=GROQ_API_KEY
        )
    
        resposta_ia = chat.invoke([HumanMessage(content=mensagem_usuario)]).content
    except Exception as e:
        return jsonify({"erro": f"erro ao gerar respostas: {str(e)}"}), 500
        
    #guardar historico conversar excel
    # data_atual = datetime.now()
    
    # df_hist = get_historico_df()    
    
    # novo_id = int(df_hist['id'].max()) + 1 if not df_hist.empty else 1
    
    # nova_linha = {
    #     'id' : novo_id,
    #     'mensagem_usuario': mensagem_usuario,
    #     'mensagem_bot': resposta_ia,
    #     'data': data_atual.strftime("Xd/%m/#Y"),
    #     'hora': data_atual.strftime("%H:%M:%S")
    # }
    # #adicionar a noiva linha no arquivo
    # df_hist = pd.concat({df_hist, pd.DataFrame([nova_linha])}, ignore_index=True)
    # save_historico_df(df_hist)
    
    #retornar na API a resposta
    return jsonify({'Resposta': resposta_ia}), 200    
        
#Execução da aplicação 
if __name__ == "__main__":
    app.run(debug=True)