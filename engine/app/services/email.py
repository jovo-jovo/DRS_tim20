from app.workers.pool import submit_task


def send_email(to, subject, body):
    """Izvršava se u worker procesu.

    Za sad samo ispisuje mejl u konzolu servera. Pravo slanje (Mailtrap SMTP)
    se dodaje ovdje, a pozivi send_email_async u ostatku koda ostaju isti.
    """
    print(f"[MEJL] Za: {to}\n[MEJL] Naslov: {subject}\n{body}\n", flush=True)


def send_email_async(to, subject, body):
    """Šalje mejl u zasebnom procesu, pa HTTP zahtjev ne čeka na slanje."""
    submit_task(send_email, to, subject, body)
