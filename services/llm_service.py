import os
from typing import List, Dict, Any
import google.generativeai as genai
from groq import Groq
from dotenv import load_dotenv
from PIL import Image
from prompts.system_prompt import SYSTEM_PROMPT

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Configura a biblioteca do Google
api_key_gemini = os.getenv("GEMINI_API_KEY")
if not api_key_gemini:
    raise ValueError("A variável GEMINI_API_KEY não foi encontrada no arquivo .env")
genai.configure(api_key=api_key_gemini)

# Configura a biblioteca da Groq
api_key_groq = os.getenv("GROQ_API_KEY")


class LLMService:
    def __init__(self):
        # Configuração Gemini
        self.gemini_model_name = "gemini-3.5-flash"
        self.gemini_model = genai.GenerativeModel(
            model_name=self.gemini_model_name, system_instruction=SYSTEM_PROMPT
        )

        # Configuração Groq (Fallback)
        self.groq_model_name = "llama-3.3-70b-versatile"
        self.groq_client = Groq(api_key=api_key_groq) if api_key_groq else None

    def _formatar_historico_gemini(
        self, historico_streamlit: List[Dict[str, Any]]
    ) -> List[Any]:
        """Converte o histórico do Streamlit para o formato exigido pela API do Gemini."""
        historico_gemini = []
        for mensagem in historico_streamlit:
            role = "model" if mensagem["role"] == "assistant" else "user"
            parts = []

            if "text" in mensagem and mensagem["text"]:
                parts.append(mensagem["text"])
            if "image" in mensagem and mensagem["image"]:
                parts.append(mensagem["image"])

            if parts:
                historico_gemini.append({"role": role, "parts": parts})
        return historico_gemini

    def _formatar_historico_groq(
        self, historico_streamlit: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Converte o histórico do Streamlit para o formato de mensagens (OpenAI/Groq)."""
        # O Groq exige que o System Prompt seja enviado como a primeira mensagem da lista
        mensagens_groq = [{"role": "system", "content": SYSTEM_PROMPT}]

        for mensagem in historico_streamlit:
            role = "assistant" if mensagem["role"] == "assistant" else "user"
            texto = mensagem.get("text", "")

            # Se houver uma imagem no histórico, adicionamos um aviso textual para o modelo de texto da Groq
            if "image" in mensagem and mensagem["image"]:
                texto += " [Nota: O utilizador anexou uma imagem nesta mensagem, que foi processada pelo sistema principal]."

            mensagens_groq.append({"role": role, "content": texto})

        return mensagens_groq

    def _enviar_mensagem_groq(
        self,
        mensagem_texto: str,
        contexto_tempo: str,
        historico_streamlit: List[Dict[str, Any]],
    ) -> str:
        """Executa a chamada de contingência utilizando a API da Groq."""
        if not self.groq_client:
            return "Erro: O serviço principal falhou e a chave da Groq não está configurada para contingência."

        # Monta o histórico no formato adequado
        mensagens = self._formatar_historico_groq(historico_streamlit)

        # Adiciona a mensagem atual do utilizador com o contexto de tempo
        texto_final = f"{mensagem_texto}{contexto_tempo}"
        mensagens.append({"role": "user", "content": texto_final})

        # Chamada de chat completion da Groq
        chat_completion = self.groq_client.chat.completions.create(
            messages=mensagens,
            model=self.groq_model_name,
            temperature=0.7,
        )

        # Captura o texto da resposta
        resposta_texto = chat_completion.choices[0].message.content

        # Cria a indicação visual formatada em Markdown
        indicacao = f"\n\n> *Sua requisição foi respondida por outro modelo ({self.groq_model_name}) devido ao limite do uso do {self.gemini_model_name}.*"

        return f"{resposta_texto}{indicacao}"

    def enviar_mensagem(
        self,
        mensagem_texto: str,
        contexto_tempo: str,
        imagem: Image.Image = None,
        historico_streamlit: List[Dict[str, Any]] = None,
    ) -> str:
        """
        Tenta enviar a requisição para o Gemini. Caso falhe, aciona o fallback para a Groq.
        """
        # TENTATIVA PRINCIPAL: Gemini
        try:
            texto_final = f"{mensagem_texto}{contexto_tempo}"

            if historico_streamlit:
                historico_formatado = self._formatar_historico_gemini(
                    historico_streamlit
                )
                chat = self.gemini_model.start_chat(history=historico_formatado)
            else:
                chat = self.gemini_model.start_chat(history=[])

            conteudo_turno = []
            if imagem:
                conteudo_turno.append(imagem)
            conteudo_turno.append(texto_final)

            resposta = chat.send_message(conteudo_turno)
            return resposta.text

        except Exception as e_gemini:
            # SE O GEMINI FALHAR: Ativa automaticamente o Groq
            print(
                f"Aviso: Falha no Gemini ({e_gemini}). Ativando fallback para Groq..."
            )

            try:
                # Se uma imagem foi enviada nesta rodada, alertamos o modelo de texto
                texto_ajustado = mensagem_texto
                if imagem:
                    texto_ajustado += " [O utilizador enviou uma imagem, analise o problema com base na descrição textual fornecida]."

                return self._enviar_mensagem_groq(
                    mensagem_texto=texto_ajustado,
                    contexto_tempo=contexto_tempo,
                    historico_streamlit=historico_streamlit,
                )
            except Exception as e_groq:
                return f"Erro crítico em ambos os serviços de IA.\nGemini: {str(e_gemini)}\nGroq: {str(e_groq)}"
