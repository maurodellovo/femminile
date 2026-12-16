"""Manda una notifica Web Push all'app Femminile con i risultati nuovi.

Il segreto PUSH (creato dall'app con "Attiva notifiche") contiene l'iscrizione del telefono
e la chiave VAPID generata sul telefono: {"sub": {...}, "d": "...", "pub": "..."}.
Può essere anche una lista di più iscrizioni."""
import json, os, sys
from pywebpush import webpush, WebPushException

NOMI = {"SP RENO CENTESE": "Reno Centese"}

def nome(s):
    return NOMI.get(s) or " ".join(w if w in ("ASD", "HSL", "SP") else w.capitalize() for w in s.split())

def main():
    segreto = os.environ.get("PUSH", "").strip()
    if not segreto:
        print("Segreto PUSH non impostato: nessuna notifica"); return
    iscrizioni = json.loads(segreto)
    if isinstance(iscrizioni, dict):
        iscrizioni = [iscrizioni]

    if os.environ.get("PROVA") == "true":
        titolo, righe = "Femminile · prova", ["Le notifiche funzionano ✅"]
    else:
        novita = json.load(open(os.environ["NOVITA"], encoding="utf-8")) if os.path.exists(os.environ.get("NOVITA", "")) else []
        if not novita:
            print("Nessun risultato nuovo"); return
        righe = [f"{nome(p['casa'])} {p['gc']}-{p['go']} {nome(p['ospite'])} · {p['g']}ª {p['fase'][:1]}" for p in novita]
        titolo = "⚽ Nuovo risultato" if len(righe) == 1 else f"⚽ {len(righe)} nuovi risultati"

    dati = json.dumps({"title": titolo, "body": "\n".join(righe), "url": "./#partite"}, ensure_ascii=False)
    errori = 0
    for i in iscrizioni:
        try:
            webpush(subscription_info=i["sub"], data=dati, vapid_private_key=i["d"],
                    vapid_claims={"sub": "mailto:noreply@github.com"}, ttl=86400)
            print("Notifica inviata:", titolo)
        except WebPushException as e:
            errori += 1
            stato = getattr(e.response, "status_code", None)
            print(f"Invio non riuscito ({stato}): se è 404 o 410 l'iscrizione è scaduta, ripremi 'Attiva notifiche'")
    if errori == len(iscrizioni):
        sys.exit(1)

if __name__ == "__main__":
    main()
