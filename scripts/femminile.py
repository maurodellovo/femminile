"""Scarica calendario e classifica del campionato femminile UISP Bologna (Calcio a 8 - Fun League)
e scrive docs/data.json per la pagina."""
import collections, datetime as dt, json, os, re, sys, time
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

TORNEO = os.environ.get("TORNEO", "384")
BASE = "https://calcio.uispbologna.it/calcio/"
PAGINA = BASE + f"dettaglio_torneo_view.php?editid1={TORNEO}"
CALENDARIO = BASE + "calendario_list.php?goto={n}&masterkey1=1&masterkey2=" + TORNEO + "&mastertable=dettaglio_torneo"
USCITA = os.path.join(os.path.dirname(__file__), "..", "docs", "data.json")
ROMA = ZoneInfo("Europe/Rome")

sess = requests.Session()
sess.headers["User-Agent"] = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"


def scarica(url):
    for t in range(3):
        try:
            r = sess.get(url, timeout=40)
            r.raise_for_status()
            r.encoding = "utf-8"
            return r.text
        except Exception as e:
            print("Errore", url, e)
            time.sleep(5 * (t + 1))
    return None


def record(html):
    """Le pagine del sito sono tabelle generate: ogni cella ha data-field e un record id."""
    soup = BeautifulSoup(html, "html.parser")
    rec = collections.OrderedDict()
    for sp in soup.select("span[id^=edit]"):
        td = sp.find_parent("td")
        if not td or not td.get("data-field"):
            continue
        k = (td.get("data-pageid"), td.get("data-record-id"))
        rec.setdefault(k, {})[td["data-field"]] = sp.get_text(" ", strip=True)
    titolo = soup.find("title")
    return list(rec.values()), soup


def partita(r):
    m = re.match(r"(\d+)\s+(\w+)", r.get("giornatagirone", ""))
    prog = r.get("programmazione_incontro", "")
    d = re.search(r"(\d\d)/(\d\d)/(\d{4})\s+(\d\d:\d\d)?", prog)
    campo = re.search(r"al campo\s+(.*)$", prog)
    ris = re.match(r"\s*(\d+)\s*-\s*(\d+)\s*$", r.get("risultato", ""))
    return {
        "id": r.get("id"),
        "g": int(m.group(1)) if m else 0,
        "fase": m.group(2).capitalize() if m else "",
        "casa": r["home"], "ospite": r["guest"],
        "gc": int(ris.group(1)) if ris else None, "go": int(ris.group(2)) if ris else None,
        "risultato": r.get("risultato", "").strip(),
        "data": f"{d.group(3)}-{d.group(2)}-{d.group(1)}" if d else "",
        "ora": (d.group(4) or "") if d else "",
        "campo": campo.group(1).strip() if campo else "",
    }


def main():
    html = scarica(PAGINA)
    if not html:
        sys.exit("Pagina del torneo non raggiungibile")
    righe, soup = record(html)
    classifica = [{
        "squadra": r["squadra_id"], "g": int(r.get("giocate") or 0), "v": int(r.get("vinte") or 0),
        "n": int(r.get("pareggiate") or 0), "p": int(r.get("perse") or 0),
        "gf": int(r.get("goal_fatti") or 0), "gs": int(r.get("goal_subiti") or 0),
        "dr": int(r.get("goal_diff") or 0), "pt": int(r.get("punteggio") or 0),
    } for r in righe if "punteggio" in r and r.get("squadra_id")]
    partite = {p["id"]: p for p in (partita(r) for r in righe if "home" in r and "guest" in r)}

    # le altre pagine del calendario
    for n in range(1, 30):
        h = scarica(CALENDARIO.format(n=n))
        if not h:
            break
        nuove = [partita(r) for r in record(h)[0] if "home" in r and "guest" in r]
        prima = len(partite)
        for p in nuove:
            partite[p["id"]] = p
        print(f"pagina {n}: {len(nuove)} partite ({len(partite) - prima} nuove)")
        if not nuove or len(partite) == prima and n > 1:
            break

    # numerazione unica delle giornate: il ritorno continua dopo l'ultima giornata d'andata
    max_andata = max([p["g"] for p in partite.values() if p["fase"].lower() == "andata"] or [0])
    for p in partite.values():
        p["n"] = p["g"] + (max_andata if p["fase"].lower() == "ritorno" else 0)

    if not classifica or not partite:
        sys.exit("Dati non trovati: forse il sito è cambiato")

    nome = soup.find("title").get_text(strip=True) if soup.find("title") else ""
    voce = soup.find(string=re.compile(r"CALCIO A 8|FUN LEAGUE", re.I))
    dati = {
        "torneo": voce.strip() if voce else "Campionato femminile UISP Bologna",
        "fonte": PAGINA,
        "classifica": classifica,
        "partite": sorted(partite.values(), key=lambda p: (p["n"], p["data"], p["ora"])),
    }
    vecchi = {}
    if os.path.exists(USCITA):
        vecchi = json.load(open(USCITA, encoding="utf-8"))
    cambiato = {k: vecchi.get(k) for k in dati} != dati
    dati["aggiornato"] = dt.datetime.now(ROMA).strftime("%Y-%m-%dT%H:%M") if cambiato else vecchi.get("aggiornato")
    dati["controllato"] = dt.datetime.now(ROMA).strftime("%Y-%m-%dT%H:%M")
    with open(USCITA, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=1)

    # risultati nuovi o cambiati rispetto all'ultimo salvataggio (per le notifiche)
    if os.environ.get("NOVITA") and vecchi.get("partite"):
        prima = {p["id"]: p for p in vecchi["partite"]}
        novita = [p for p in dati["partite"] if p["gc"] is not None
                  and (p["id"] not in prima or (prima[p["id"]]["gc"], prima[p["id"]]["go"]) != (p["gc"], p["go"]))]
        with open(os.environ["NOVITA"], "w", encoding="utf-8") as f:
            json.dump(novita, f, ensure_ascii=False)
        print(f"{len(novita)} risultati nuovi")
    print(f"{len(classifica)} squadre, {len(partite)} partite, cambiato={cambiato}")


if __name__ == "__main__":
    main()
