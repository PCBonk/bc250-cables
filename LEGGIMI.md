# Cavo di alimentazione BC-250 via J2000/J2001 — ordine LCSC Cable

## Pacchetto per la produzione
Tutto quello che serve è in `BC250-PWR-Y_rev4_LCSC.zip`:
- `BC250_power_cables_drawing.pdf`: disegno tecnico. Pagina 1 = schema dello splitter, pagina 2 = tabella dei fili e note
- `BOM.csv`: distinta dei materiali (BOM, Bill Of Materials)
- `render_cavo.png`: render illustrativo, solo come riferimento visivo (le misure valide sono nel PDF)
- `ordine_note.txt`: testo da incollare nel campo note dell'ordine

Come ordinare su https://lcsccable.com/customize:
1. Carica il PDF e la BOM (e il render come immagine di riferimento, se il modulo lo permette).
2. Quantità: 1 splitter, oppure 2 per avere un ricambio.
3. Incolla il contenuto di `ordine_note.txt` nel campo note.
4. Prima di confermare la spedizione, controlla le foto che ti mandano: guaina ROSSA sul ramo J2000,
   BLU sul ramo J2001, e cavità confrontate con le mappe del disegno (T4 di J2001 vuota).

## Stato dell'ordine LCSC
- 09/12/2026: LCSC ha inviato il disegno **XL2611190314 rev A** (2 pezzi). Il PDF è conservato in locale e non è
  pubblicato qui, perché il cartiglio lo indica come proprietà di LCSC.
- Verifica della rev A: pinout e lunghezze sono corretti. LCSC numera l'alloggiamento 44133 con i pin 4/8 dal lato
  della freccia a V e i pin 1/5 dal lato della scritta "molex". Con la V a sinistra (scheda col PCB in basso) risulta:
  - J2000 (P2): 12V sui pin 5-7, GND sui pin 1-3, pin 4 e 8 vuoti (LED);
  - J2001 (P3): 12V sui pin 6-8, GND sui pin 2-4, pin 1 e 5 vuoti (PGD e B4).

  Questo coincide con il pinout della scheda **solo se** sugli header J2000/J2001 la V/triangolino sta a sinistra.
  Va verificato sulla scheda prima del primo avvio.
- 11/12/2026: chieste a LCSC queste modifiche:
  - guaina ROSSA sul ramo J2000 e BLU sul ramo J2001 (nella rev A erano bianche);
  - BOM corretta: 8 fili da 50 mm + 12 da 100 mm (nella rev A c'era scritto L2 = 150 mm);
  - conferma che P1 è una spina con pin maschi e chiavetta EPS12V;
  - giunzioni a stagno accettate (crimpate o a ultrasuoni se non costano di più), con 12V e GND isolate separatamente;
  - foto della faccia di innesto di P2 e P3 prima della spedizione.

- 14/12/2026: ricevuto il disegno aggiornato (file `XL2611190314-1`, ancora marcato "REV A" del 09/12, conservato in
  locale). Contiene tutte le modifiche richieste ed è **approvato**:
  - guaina ROSSA "J2000" e BLU "J2001";
  - quote 50±5 e 100±5 mm; nella BOM i fili sono tagliati a 63 e 113 mm (margine per spelatura e crimpatura);
  - P1 = Molex 39012081 (plug serie 5559, si accoppia con le femmine 5557 come il 39-01-2080 dei cavi EPS) con
    terminali maschi 39000040 (serie 5558, 24–18 AWG): spina maschio, entra nel cavo CPU;
  - P2/P3 = Molex 44133-0800 (BMI) con terminali 43030-0038 (18 AWG, isolante fino a 1,85 mm);
  - giunzioni a stagno separate per 12V e GND, ognuna nella sua guaina, più guaina esterna;
  - piedinatura invariata rispetto alla rev A (vedi sopra).

  Da chiedere insieme all'approvazione: marcare il disegno come rev B (o confermare che va in produzione questa
  versione) e mandare le foto della faccia di innesto di P2 e P3 prima della spedizione.
  All'arrivo: prova a secco di P1 nel cavo CPU del PSU (chiavetta EPS).

## Alimentatore
Thermaltake Toughpower SFX Gold, lo stesso PSU dell'Orange Pi 5 Plus (repo PCBonk/opi5plus-power). È modulare:
lo splitter si infila **in fondo** al cavo CPU, dove il connettore è femmina, e mai nella presa del PSU, che ha una
piedinatura non standard. Da controllare sull'etichetta:
- la potenza: nei documenti compaiono sia 550 W sia il codice TR-TGFX850;
- che l'alimentatore sia single rail (una sola riga +12V).

## Schema
Un solo cavo a Y (splitter), niente più adattatore PCIe:

| Estremità | Connettore | Fili |
|---|---|---|
| END 1, lato PSU (alimentatore) | EPS12V 8 pin maschio (EPS12V = connettore CPU a 8 pin), tutte e 8 le cavità usate | 4× +12V, 4× GND, 18 AWG |
| Giunzioni S1 / S2 | S1 = +12V, S2 = GND; ognuna unisce 4 fili in ingresso e 6 in uscita | — |
| END 2, scheda | Micro-Fit BMI → J2000 | 3× +12V, 3× GND, 18 AWG |
| END 3, scheda | Micro-Fit BMI → J2001 | 3× +12V, 3× GND, 18 AWG |

Lunghezze: tronco L1 = 50 mm (EPS → giunzioni), rami L2 = 100 mm (giunzioni → J2000/J2001), quindi 150 mm in totale come prima.
Il connettore PCIe J1000 della scheda va collegato **direttamente** al cavo PCIe 8 pin del PSU (nessun cavo custom).
Quindi la scheda è alimentata in parallelo: PCIe → J1000 e CPU/EPS → splitter → J2000 + J2001.

### Alimentazione in parallelo (J1000 + splitter)
- Si può fare perché l'alimentatore è **single rail** (una sola linea da 12V): tutti i cavi partono dalla stessa uscita.
- **Mai due alimentatori diversi** su J1000 e sullo splitter.
- A 320 W la corrente (circa 27 A) si divide su 7 pin +12V (3 PCIe + 4 EPS): circa 4 A per pin.
  La ripartizione non è 50/50, dipende dalla resistenza di cavi e contatti.
- Se lo splitter si sfila sotto carico, tutto passa su J1000 (circa 9 A per pin, oltre il limite):
  i connettori BMI vanno fissati con una fascetta.

## Perché questi componenti
- J2000 e J2001 sono header Micro-Fit **BMI** (Blind-Mate Interface, innesto "alla cieca" sul backplane del rack),
  cioè ALLTOP compatibili con Molex 44428-0801. Si accoppiano solo con gli alloggiamenti BMI (44133-0800),
  **non** con i Micro-Fit standard 43025.
- Il terminale Micro-Fit 3.0 accetta al massimo filo da 18 AWG. Il carico è al massimo 320 W in overclock,
  diviso su 6 fili da +12V, quindi circa 4,5 A per filo: è entro i limiti.
- Lo splitter è maschio lato PSU, così si inserisce nel cavo CPU originale dell'alimentatore.
- **Corrente sul connettore EPS**: con un solo cavo dal PSU passano fino a circa 27 A (320 W / 12 V) su 4 pin +12V,
  cioè circa 6,7 A per pin. Per questo vanno usate tutte e 8 le cavità EPS e, se possibile, i terminali Mini-Fit Jr
  HCS (High Current System, versione ad alta corrente). Controlla anche che il cavo CPU del tuo PSU regga almeno 300 W
  (di solito è così per gli EPS 8 pin).
- Le giunzioni servono perché i terminali Micro-Fit e Mini-Fit accettano un solo filo da 18 AWG ciascuno:
  da 4 fili +12V lato PSU non si può passare a 6 fili lato scheda senza unirli.
- Rispetto ai cavi precedenti, J2000 e J2001 sono cablati allo stesso modo (stesse cavità); cambia solo la sorgente.
- **J2001 pin PGD**: è il segnale PGOOD (Power Good). Se viene messo a massa, la scheda si spegne,
  quindi quella cavità deve restare vuota.

## Pinout della scheda (fonte: mothenjoyer69/bc250-documentation, corretto il 25/02/2026)
```
Scheda con il PCB in basso, vista frontale dei connettori; v = triangolino del pin 1
        J2000                J2001
   v                     v
[ LED1 12V 12V 12V ]  [ 12V 12V 12V PGD ]
[ LED2 GND GND GND ]  [ GND GND GND GND ]
```
Nota: il sito elektricm.github.io riporta ancora per J2001 la versione vecchia e sbagliata.

## Pinout lato alimentatore (standard)
- EPS12V 8 pin: pin 1-4 massa, pin 5-8 +12V. I fili gialli stanno dalla parte del gancio.
- Sullo splitter tutte e 8 le cavità EPS sono occupate.

## Controlli prima del primo avvio (obbligatori)
1. **Sulla scheda, a PSU spento**, misura la continuità con il multimetro tra i pin 12V di J1000 e le cavità
   che il disegno indica come 12V su J2000 e J2001. Fai lo stesso con le masse, per esempio con la vite
   dell'M.2. Così confermi l'orientamento.
2. **Sul cavo**: verifica che non ci sia continuità tra +12V e GND, che ogni pin +12V dell'EPS arrivi a tutte
   le cavità 12V di entrambi i rami (idem per GND) e che la cavità T4 del ramo J2001 sia vuota.
3. Inserisci lo splitter nel cavo CPU del PSU: i fili gialli dello splitter devono corrispondere ai fili
   gialli del PSU. Non scambiare i rami: quello etichettato J2000 va su J2000.
4. **Ramo ROSSO = J2000, ramo BLU = J2001.** I due connettori sono identici ma non intercambiabili:
   scambiarli mette +12V sul pin PGD o sui pin LED. Segna anche la scheda vicino agli header con gli stessi colori.
5. I connettori BMI non hanno un gancio di blocco. Dopo una prova a secco nella posizione giusta, unisci i due
   connettori affiancati (J2000 a sinistra, J2001 a destra, guardando la scheda col PCB in basso) con una fascetta
   o colla a caldo: così diventano un blocco unico che entra in un solo modo e non si sfila.
6. Al primo carico pesante (giochi, FurMark) controlla con le dita che **entrambi** i cavi (PCIe su J1000 e splitter)
   e i connettori non si scaldino.

## Rigenerare i disegni
`python3 genera_disegni.py /home/marco/bc250-cavi` e `python3 render_cavo.py /home/marco/bc250-cavi` (per esempio per cambiare le lunghezze `L1` = 50 mm e `L2` = 100 mm)
