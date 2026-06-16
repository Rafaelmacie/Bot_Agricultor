from datetime import datetime
import pytz


def obter_contexto_temporal() -> str:
    """
    Captura o horário atual e define o período do dia para adaptar as dicas do chatbot.
    """
    # Configuração de fuso horário local
    fuso_horario = pytz.timezone("America/Fortaleza")
    agora = datetime.now(fuso_horario)
    hora = agora.hour

    if 5 <= hora < 12:
        periodo = "manhã"
    elif 12 <= hora < 18:
        periodo = "tarde"
    else:
        periodo = "noite"

    hora_formatada = agora.strftime("%H:%M")

    # Retorna uma instrução de sistema disfarçada para ser enviada junto com o prompt do usuário
    return f"\n\n[Contexto interno: O horário atual do usuário é {hora_formatada} ({periodo}). Inclua dicas ou adaptações na sua resposta que façam sentido para o período da {periodo}.]"
