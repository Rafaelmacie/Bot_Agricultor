import streamlit as st
from services.llm_service import LLMService
from ui.chat_interface import render_chat_interface

def main():
    """
    Ponto de entrada da aplicação. 
    Inicializa os serviços e injeta as dependências na interface.
    """
    # Bloco try-except para capturar erros caso a chave de API não esteja no .env
    try:
        # Instancia o serviço de comunicação com o Gemini
        llm_service = LLMService()
    except ValueError as e:
        # Exibe um erro amigável na tela caso o .env não esteja configurado
        st.error(f"Erro de configuração: {e}")
        st.info("Verifique se o arquivo .env foi criado na raiz do projeto contendo a sua GEMINI_API_KEY.")
        st.stop()

    # Inicia a renderização da interface passando o serviço como parâmetro
    render_chat_interface(llm_service)

if __name__ == "__main__":
    main()