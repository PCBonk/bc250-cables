# Cavo alimentazione custom 5V/6A per Orange Pi 5 Plus — con fusibile PTC integrato

Custom power cable project for LCSC cable assembly service.
Progetto per il servizio di assemblaggio cavi custom di LCSC.

---

## 1. Applicazione / Application

Alimenta un **Orange Pi 5 Plus** dalla rail **5V di un PSU ATX** (che non negozia PD, resta a 5V fissi).
Il cavo preleva i 5V da un connettore **SATA power maschio** del PSU e termina con un **USB-C maschio** da innestare nella porta di alimentazione della board.

Power an Orange Pi 5 Plus from the **5V rail of an ATX PSU** (board does not negotiate PD, 5V fixed). The cable takes 5V from a PSU **male SATA power** plug and ends with a **male USB-C** plug for the board's power port.

## 2. Schema a blocchi / Block diagram

```
PSU ATX ── SATA power M ──[cavo 40 cm]──[PTC 6A in overmold]── USB-C M ──► Orange Pi 5 Plus
 5V (pin 7,8,9) ────────────────────────── VBUS (A4/A9/B4/B9)
 GND (pin 4,5,6,10,12) ─────────────────── GND  (A1/A12/B1/B12)
 CC (A5/B5) ──[56kΩ]──► VBUS   (annuncia 5V, nessun chip PD)
```

## 3. Specifica elettrica / Electrical spec

| Parametro | Valore |
|---|---|
| Tensione nominale | 5 V DC (rail PSU ATX) |
| Corrente continua max | **6 A** |
| Caduta di tensione totale a 6 A | **≤ 0,15 V** (resistenza di loop ≤ 25 mΩ) |
| Tensione misurata a valle a 6 A | ≥ 4,85 V |
| Fusibile | **PTC resettabile (polyfuse), Ihold 6,0 A, Itrip ≈ 12 A, Vmax ≥ 16 V**, saldato in linea su VBUS dentro overmold — **non richiede sostituzione** (si ripristina da solo) |
| USB-C | solo VBUS/GND + Rp 56 kΩ su CC1/CC2 verso VBUS; **nessun circuito PD**; D+/D-/SBU non collegati |
| Hi-pot | 500 V DC, 1 s, VBUS/GND vs. shell: corrente di dispersione < 1 mA |
| Resistenza di isolamento | ≥ 100 MΩ |

## 4. Cavo / Cable

- Lunghezza: **40 cm ± 2 cm** (corto per minimizzare la caduta)
- Conduttori: **2× 20 AWG per VBUS, 2× 20 AWG per GND** (≈ 17 AWG equivalente), 1× 28 AWG per CC
- Isolamento: PVC, padrão UL2464 (o UL1007), OD cavo ≤ 6 mm
- Schermatura: non richiesta

## 5. Connettori / Connectors

### Lato PSU — SATA power 15 pin MASCHIO
- **5V → pin 7, 8, 9** (tutti e tre in parallelo)
- **GND → pin 4, 5, 6, 10, 12**
- **Pin 13, 14, 15 (12V) e pin 1, 2, 3 (3.3V): NON peuplare / leave unpopulated** (per sicurezza non collegare mai 12V alla board)

### Lato board — USB-C MASCHIO (plug)
- VBUS: A4, A9, B4, B9
- GND: A1, A12, B1, B12
- CC1 (A5), CC2 (B5): ciascuno con **Rp = 56 kΩ ±1%, 0402** verso VBUS
- D+/D- (A6/A7, B6/B7), SBU: NC

## 6. Meccanica / Mechanical

- Overmold in PVC su entrambi i connettori, con strain relief
- Compartimento overmold intermedio (vicino al lato PSU) che contiene il **PTC in package 2920** in serie su VBUS
- Etichetta termoretraibile: `5V 6A MAX — Orange Pi 5 Plus`
- RoHS

## 7. Collaudo / Testing (per ogni pezzo)

1. Continuità pin-to-pin secondo lo schema
2. Nessuna continuità verso pin 12V/3.3V del SATA
3. Hi-pot 500 V DC 1 s
4. Test di carico: 5 V / 6 A per 10 min, misurare V ≥ 4,85 V lato USB-C e ΔV ≤ 0,15 V
5. Verifica PTC: non deve intervenire a 6 A; deve intervenire (e autoreset) in cortocircuito

## 8. Quantità / Quantity

10 pz (campione + scorta). Target di prezzo: vedere BOM.

## 9. Note di sicurezza / Safety notes

- Il cavo trasporta SOLO 5V: i pin 12V del connettore SATA vanno lasciati vuoti.
- Il PTC è autoresettante: dopo un corto, togliendo il corto il cavo torna operativo senza sostituzioni.
- Non collegare la board a due alimentazioni contemporaneamente.
