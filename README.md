## Bot Agricultor

- Respostas especializadas em agricultura;
- Aceita upload de imagens;
- Guarda o estado da conversa;
- Usa o Gemini como modelo padrão e o Groq como fallback;

## Passo a passo para rodar o chatbot:

* Rodar um `git clone https://github.com/Rafaelmacie/Bot_Agricultor`
* Dentro da pasta do projeto, rodar um `python -m venv venv` para criar o ambiente de desenvolvimento
* Ativar a venv com `.\venv\Scripts\Activate.ps1` || `venv\Scripts\activate` || `source venv/bin/activate`
* Instalar as dependências com `pip install -r requirements.txt`
* Criar um arquivo .env
* Copiar o conteúdo de .env.example e colar dentro da nova .env
* Substituir o valor de exemplo pela sua chave real gerada no Playground do Groq e a do Google AI Studio
* Rodar o comando `streamlit run main.py`