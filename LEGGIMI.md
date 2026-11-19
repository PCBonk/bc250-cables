# Cavi di alimentazione BC-250 via J2000/J2001 — ordine LCSC Cable

## Cosa caricare su https://lcsccable.com/customize
- `BC250_power_cables_drawing.pdf` — disegno tecnico, pagina 1 = cavo A, pagina 2 = cavo B
- `BOM.csv` — distinta dei materiali (BOM, Bill Of Materials)
- Quantità: 1 cavo A + 1 cavo B (eventualmente 2+2 per avere ricambi)
- Testo da incollare nel campo note:
  > Two different cables, see drawing pages 1 and 2. Board-side housing MUST be Micro-Fit BMI 44133-0800
  > (not standard 43025). Cable B cavity T4 must stay empty. Please send a photo of the board-side
  > connector with wire colours before shipping.

## Schema
| Cavo | Dal PSU (alimentatore) | Alla BC-250 | Fili |
|---|---|---|---|
| A | cavo CPU/EPS12V 8 pin (EPS12V = connettore CPU a 8 pin) | J2000 | 3× +12V, 3× GND, 18 AWG |
| B | cavo PCIe 8 pin (6+2) | J2001 | 3× +12V, 3× GND, 18 AWG |

Il connettore PCIe J1000 della scheda resta scollegato.

## Perché questi componenti
- J2000 e J2001 sono header Micro-Fit **BMI** (Blind-Mate Interface, innesto "alla cieca" sul backplane del rack),
  cioè ALLTOP compatibili con Molex 44428-0801. Si accoppiano solo con gli alloggiamenti BMI (44133-0800),
  **non** con i Micro-Fit standard 43025.
- Il terminale Micro-Fit 3.0 accetta al massimo filo da 18 AWG. Il carico è al massimo 320 W in overclock,
  diviso su 6 fili da +12V, quindi circa 4,5 A per filo: è entro i limiti.
- Gli adattatori sono maschi lato PSU, così si inseriscono nei cavi originali dell'alimentatore.
  Le chiavi EPS e PCIe sono diverse, quindi i due cavi non si possono scambiare.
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
- PCIe 8 pin: pin 1-3 +12V, pin 5/7/8 massa, pin 4/6 sense (rilevamento cavo). I fili neri stanno dalla parte del gancio.
- Sull'adattatore restano vuote le cavità EPS 4 e 8 e quelle PCIe 4 e 6.

## Controlli prima del primo avvio (obbligatori)
1. **Sulla scheda, a PSU spento**, misura la continuità con il multimetro tra i pin 12V di J1000 e le cavità
   che il disegno indica come 12V su J2000 e J2001. Fai lo stesso con le masse, per esempio con la vite
   dell'M.2. Così confermi l'orientamento.
2. **Sul cavo**: verifica che non ci sia continuità tra +12V e GND e che la cavità T4 del cavo B sia vuota.
3. Inserisci l'adattatore nel cavo del PSU: i fili gialli dell'adattatore devono corrispondere ai fili
   gialli del PSU.
4. Il connettore BMI non ha un gancio di blocco. Fissalo con una fascetta, così non si sfila.
5. Al primo carico pesante (giochi, FurMark) controlla con le dita che cavi e connettori non si scaldino.

## Rigenerare i disegni
`python3 genera_disegni.py /home/marco/bc250-cavi` (per esempio per cambiare la lunghezza `LEN`, ora 150 mm)
