import streamlit as st
from PIL import Image
from utils.time_helper import obter_contexto_temporal
from services.llm_service import LLMService


def inicializar_estado():
    """
    Inicializa o histórico de mensagens no session_state do Streamlit,
    garantindo que os dados persistam entre os reloads da página.
    """
    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []


def exibir_historico():
    """
    Varre o histórico guardado e renderiza os balões de chat correspondentes.
    Apoiado na estrutura multimodal, exibe texto e imagem caso existam no turno.
    """
    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            if "text" in msg and msg["text"]:
                st.markdown(msg["text"])
            if "image_display" in msg and msg["image_display"]:
                st.image(
                    msg["image_display"],
                    caption="Imagem anexada",
                    use_container_width=True,
                )


def render_chat_interface(llm_service: LLMService):
    """
    Função principal que renderiza a interface do usuário e gerencia o fluxo de entrada e saída.
    """
    st.set_page_config(
        page_title="Carlinhos - Assistente Agrícola", page_icon="🌱", layout="centered"
    )

    st.title("Carlinhos - Seu Assistente Virtual Agrícola")
    st.caption(
        "Especialista em agronomia, manejo de plantio e identificação de pragas/doenças."
    )

    # Garante que a lista de histórico exista
    inicializar_estado()

    # Renderiza o que já foi conversado até o momento
    exibir_historico()

    # Barra lateral dedicada ao upload de arquivos para manter o chat limpo
    with st.sidebar:
        st.header("🔍 Análise de Plantio")
        st.write(
            "Envie uma foto nítida das folhas, do solo ou de sintomas visíveis para uma avaliação inteligente."
        )

        foto_upload = st.file_uploader(
            "Selecione uma imagem:",
            type=["png", "jpg", "jpeg"],
            help="Formatos aceitos: PNG, JPG, JPEG",
        )

        imagem_pil = None
        if foto_upload:
            imagem_pil = Image.open(foto_upload)
            st.image(
                imagem_pil,
                caption="Imagem carregada para envio",
                use_container_width=True,
            )

    # Campo de entrada de texto fixado na parte inferior
    if prompt := st.chat_input("Olá, como posse te ajudar hoje?"):

        # 1. Renderiza imediatamente a mensagem do usuário na tela
        with st.chat_message("user"):
            st.markdown(prompt)
            if imagem_pil:
                st.image(imagem_pil, caption="Imagem anexada", use_container_width=True)

        # 2. Registra o turno do usuário no histórico estruturado
        # Guardamos 'image' (para a API) e 'image_display' (para renderizar na interface)
        nova_mensagem_usuario = {
            "role": "user",
            "text": prompt,
            "image": imagem_pil,
            "image_display": imagem_pil,
        }
        st.session_state.mensagens.append(nova_mensagem_usuario)

        # 3. Captura o contexto temporal atualizado
        contexto_tempo = obter_contexto_temporal()

        # 4. Processa a resposta do modelo exibindo um feedback visual de carregamento
        with st.chat_message("assistant"):
            with st.spinner("Carlinhos está analisando..."):
                # Enviamos o histórico completo excluindo o último turno,
                # pois o texto atual e a imagem são passados explicitamente como argumentos
                resposta = llm_service.enviar_mensagem(
                    mensagem_texto=prompt,
                    contexto_tempo=contexto_tempo,
                    imagem=imagem_pil,
                    historico_streamlit=st.session_state.mensagens[:-1],
                )
                st.markdown(resposta)

        # 5. Salva a resposta do assistente no histórico do Streamlit
        st.session_state.mensagens.append({"role": "assistant", "text": resposta})
