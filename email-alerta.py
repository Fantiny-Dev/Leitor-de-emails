import imaplib
import email
from email.header import decode_header
import unicodedata
import time
from datetime import datetime

# CONFIGURAÇÕES
EMAIL = "digite seu email"
SENHA = "coloque sua senha" 

TEMPO_DE_ESPERA = 60 # Segundos entre cada verificação (1 minuto)

def verificar_emails():
    try:
        # conectar no Gmail
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL, SENHA)
        status, inbox_data = mail.select("inbox")
        total_emails = int(inbox_data[0])

        # Definir o limite para procurar apenas nos 50 emails mais recentes da caixa
        start_id = max(1, total_emails - 49)

        # buscar e-mails não lidos delimitado aos últimos 50
        status, messages = mail.search(None, f'{start_id}:{total_emails}', '(UNSEEN)')
        recent_ids = messages[0].split()

        if not recent_ids:
            pass # Nenhum email novo, não printa nada para não spammar o terminal
        else:
            print(f"[{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}] Verificando {len(recent_ids)} não lidos dentre os últimos 50 emails da caixa...")
            
            # percorrer e-mails
            for num in recent_ids:
                status, data = mail.fetch(num, '(RFC822)')
                
                # Verifica se os dados são válidos
                if not data or not isinstance(data[0], tuple):
                    continue
                    
                msg = email.message_from_bytes(data[0][1])
                
                # Decodificação do Assunto com prevenção de erro
                raw_subject = msg["subject"]
                subject = ""
                if raw_subject:
                    decoded_parts = decode_header(raw_subject)
                    for part, encoding in decoded_parts:
                        if isinstance(part, bytes):
                            subject += part.decode(encoding or "utf-8", errors="replace")
                        else:
                            subject += part
                
                sender = msg["from"]

                # Normalização para remover acentos antes da busca
                subject_clean = unicodedata.normalize('NFKD', subject).encode('ASCII', 'ignore').decode('utf-8').lower()

                if "edital" in subject_clean or "protese dentaria" in subject_clean or "boleto" in subject_clean: 
                    print("\n!!! ALERTA IMPORTANTE !!!")
                    print("Assunto:", subject) # Imprime o assunto original para leitura
                    print("De:", sender)
                    print("="*40)

                    # Marcar como lido apenas os que importam
                    mail.store(num, '+FLAGS', '\\Seen')

        mail.logout()
    except Exception as e:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Erro ao verificar e-mails: {e}")

print("Iniciando o monitoramento de e-mails...")
print(f"O terminal ficará escutando e verificando novos e-mails a cada {TEMPO_DE_ESPERA} segundos.\n")

# Loop infinito mantendo o script "escutando"
while True:
    verificar_emails()
    time.sleep(TEMPO_DE_ESPERA)
