import os
from typing import List, Dict, Any
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
from prompts.system_prompt import SYSTEM_PROMPT

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Configura a biblioteca do Google com a chave de API
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("A variável GEMINI_API_KEY não foi encontrada no arquivo .env")

genai.configure(api_key=api_key)


class LLMService:
    def __init__(self):
        self.model_name = "gemini-3.5-flash"
        self.model = genai.GenerativeModel(
            model_name=self.model_name, system_instruction=SYSTEM_PROMPT
        )

    def _formatar_historico(
        self, historico_streamlit: List[Dict[str, Any]]
    ) -> List[Any]:
        """
        Converte o histórico mantido pelo Streamlit para o formato exigido pela API do Gemini.
        """
        historico_gemini = []

        for mensagem in historico_streamlit:
            # O Gemini espera o papel do modelo como 'model' em vez de 'assistant'
            role = "model" if mensagem["role"] == "assistant" else "user"

            parts = []
            # Se houver texto na mensagem do histórico, adiciona
            if "text" in mensagem and mensagem["text"]:
                parts.append(mensagem["text"])

            # Se houver imagem guardada no histórico, adiciona
            if "image" in mensagem and mensagem["image"]:
                parts.append(mensagem["image"])

            if parts:
                historico_gemini.append({"role": role, "parts": parts})

        return historico_gemini

    def enviar_mensagem(
        self,
        mensagem_texto: str,
        contexto_tempo: str,
        imagem: Image.Image = None,
        historico_streamlit: List[Dict[str, Any]] = None,
    ) -> str:
        """
        Envia a mensagem atual junto com o histórico e a imagem (se houver) para o Gemini.
        """
        # Concatena o texto do usuário com a marcação oculta de tempo
        texto_final = f"{mensagem_texto}{contexto_tempo}"

        # Se houver histórico, inicializa o chat com a memória existente
        if historico_streamlit:
            historico_formatado = self._formatar_historico(historico_streamlit)
            # O último turno (a mensagem atual) vai no send_message
            chat = self.model.start_chat(history=historico_formatado)
        else:
            chat = self.model.start_chat(history=[])

        # Prepara o conteúdo do turno atual
        conteudo_turno = []
        if imagem:
            conteudo_turno.append(imagem)
        conteudo_turno.append(texto_final)

        try:
            # Envia a requisição multimodal para a API
            resposta = chat.send_message(conteudo_turno)
            return resposta.text
        except Exception as e:
            return f"Erro ao comunicar com o serviço de IA: {str(e)}"
