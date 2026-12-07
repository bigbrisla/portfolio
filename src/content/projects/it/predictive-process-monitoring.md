---
title: 'Tesi magistrale: deep learning spiegabile per il monitoraggio dei processi'
pitch: Mentre una richiesta di prestito è ancora aperta, prevedere il prossimo passo, quanto manca alla fine e come andrà a finire. Una LSTM e un Transformer confrontati a parità di condizioni, spiegati con attention e SHAP, e controllati contro un leakage che gonfiava benchmark pubblici.
tier: featured
order: 0.5
year: 2026
kind: Tesi magistrale · Deep learning e process mining
stack: [Python, PyTorch, SHAP, pandas, PM4Py, scikit-learn, Gradio, Docker]
cover: ../../../assets/projects/thesis-ppm/pipeline_it.png
coverAlt: 'Schema "Dal prefisso alla predizione": i primi eventi di un caso aperto vengono codificati in vettori, letti da una LSTM o da un Transformer e riassunti in un vettore di 128 numeri, da cui tre teste predicono prossima attività, tempo rimanente ed esito.'
metrics:
  - { value: '80–86%', label: 'accuratezza sulla prossima attività nei due log' }
  - { value: '7–8 giorni', label: 'errore medio sul tempo rimanente, con intervalli calibrati' }
  - { value: '0,75 / 0,68', label: 'ROC AUC sull’esito in BPIC 2012 / 2017' }
  - { value: '2', label: 'leakage scoperti in benchmark pubblici molto usati' }
sources:
  [
    thesis_it/chapters/00_abstract.tex,
    thesis_it/chapters/08_conclusions.tex,
    thesis_it/chapters/04_implementation.tex,
    README.md,
  ]
book:
  src: it
  alt: { src: en, label: 'PDF in inglese' }
  chapters:
    - { title: 'Abstract', page: 2 }
    - { title: 'Indice', page: 3 }
    - { title: '1 · Introduzione', page: 10 }
    - { title: '2 · Background', page: 14 }
    - { title: '3 · Progettazione', page: 27 }
    - { title: '4 · Implementazione', page: 37 }
    - { title: '5 · Esperimenti: modelli predittivi', page: 54 }
    - { title: '6 · Explainability e dati sintetici', page: 70 }
    - { title: '7 · Riflessioni', page: 84 }
    - { title: '8 · Conclusioni e sviluppi futuri', page: 91 }
    - { title: 'Bibliografia', page: 94 }
---

## Problema

Ogni caso di un processo aziendale (una richiesta di prestito, un sinistro, un ordine) lascia nei sistemi informativi una traccia di eventi con data e ora. Il _predictive process monitoring_ usa questi event log per dire, mentre il caso è ancora in corso, cosa succederà. La letteratura è piena di risultati di deep learning su log pubblici, ma spesso i modelli confrontati sono addestrati in condizioni diverse, le differenze raramente vengono messe alla prova contro la variabilità del riaddestramento e pochi lavori si chiedono se i modelli abbiano imparato qualcosa che non dovevano sapere.

La tesi affronta quattro domande sui log di richieste di prestito delle BPI Challenge 2012 e 2017 (13.087 e 31.509 casi):

1. Una rete basata sull'attention batte una rete ricorrente?
2. Quanto del futuro di un caso in corso si può davvero prevedere?
3. I pesi di attention e le attribuzioni SHAP concordano sul _perché_?
4. I dati sintetici aiutano sugli esiti rari?

## Cosa ho costruito

Una pipeline Python riproducibile, dai log XES grezzi a un front-end interattivo:

- **Tre task su ogni prefisso** di un caso: prossima attività (classificazione), tempo rimanente (regressione, più una variante a quantili per gli intervalli di predizione) ed esito finale: approvato, annullato o rifiutato.
- **LSTM e Transformer a parità di condizioni**: stessi input (embedding di attività e risorsa, feature di tempo e calendario, attributi del caso), stesse teste, stesso ciclo di addestramento ed early stopping. Cambia solo l'encoder della sequenza.
- **Due tipi di incertezza misurati.** Bootstrap sui _casi_ (non sui prefissi, che sono correlati) e test di McNemar per la variabilità del test set, tre seed di addestramento per la variabilità del training. Una differenza conta solo se regge a entrambi.
- **Explainability** con i pesi di attention del Transformer e SHAP (expected gradients, perché `DeepExplainer` non supporta i layer LSTM e multi-head attention), confrontati evento per evento.
- **Casi sintetici** da un modello di Markov scoperto dal log e da un generatore neurale condizionato, valutati per realismo e come modo di ribilanciare gli esiti rari.
- **Un controllo di leakage** che verifica, per ogni feature, se il suo valore poteva essere noto al momento della predizione.
- **Un front-end Gradio in Docker**: si sceglie un caso di test, si fa scorrere il numero di eventi già visti e si confrontano predizioni e spiegazioni dei due modelli con quello che è successo davvero.

![Il front-end su un caso di BPIC 2012 dopo 5 eventi: a sinistra la traccia del caso, accanto le predizioni di LSTM e Transformer su prossima attività, tempo rimanente ed esito confrontate con i valori veri, con i grafici a barre delle probabilità.](../../../assets/projects/thesis-ppm/frontend_case.png)

## Risultati

- **RQ1: nessun vincitore.** Le due architetture sono praticamente equivalenti su tutti i task. Le differenze che sembrano significative per una coppia di modelli sono grandi quanto lo scarto tra due seed della stessa architettura e cambiano segno riaddestrando. Il Transformer non è mai migliore in modo coerente; si addestra più in fretta e i suoi pesi si possono ispezionare.
- **RQ2: dipende da quanto lontano si guarda.** La prossima attività è in gran parte prevedibile (accuratezza 80–86%). Il tempo rimanente ha un errore medio di 7–8 giorni, ben sotto la baseline, e il modello a quantili dà intervalli all'80% ben calibrati. L'esito è prevedibile solo in parte (ROC AUC 0,75 e 0,68), e feature più ricche o ribilanciamenti spostano gli errori tra le classi senza ridurli. Il limite sta nel log, non nei modelli.
- **RQ3: concordano su cosa conta, non su dove.** Entrambe indicano la sequenza delle attività, ma SHAP si concentra sugli ultimi eventi mentre l'attention si distribuisce su tutto il prefisso (correlazione di rango 0,2–0,5).
- **RQ4: i dati sintetici non hanno aiutato.** Bilanciare le classi a livello di caso sbilancia i prefissi su cui i modelli si addestrano davvero, e un generatore appreso dai casi di training non può aggiungere informazione che quei casi non contengono.

![Risultati per lunghezza del prefisso su BPIC 2012 e 2017: per prossima attività, tempo rimanente ed esito le curve di LSTM e Transformer quasi si sovrappongono e stanno ben sopra la baseline tratteggiata; l'errore sul tempo rimanente scende man mano che si vede più del caso.](../../../assets/projects/thesis-ppm/results_by_prefix_length_it.png)

### Le spiegazioni hanno trovato due leakage

Il risultato più utile non è stato una metrica. In BPIC 2017 SHAP attribuiva il 67% dell'importanza sull'esito a un solo attributo, `CreditScore`. Scavando: è scritto sull'evento di creazione dell'offerta ma vale più di zero solo per le offerte che verranno accettate (15.256 su 15.260). Codifica il futuro, e con lui la macro-F1 sull'esito arrivava a 0,60. Un controllo nato da quel caso ha poi trovato eventi registrati nella stessa transazione di sistema dell'esito (stesso timestamp, ordine arbitrario), che lo rivelavano nel 3,8% e nel 4,1% dei prefissi. Entrambi i problemi riguardano benchmark molto usati; la tesi li documenta e ne misura l'effetto.

![Quota di importanza per posizione nel prefisso su BPIC 2012 e 2017, per i tre task. SHAP di entrambi i modelli sale bruscamente sugli ultimi eventi, mentre l'attention del Transformer resta quasi piatta.](../../../assets/projects/thesis-ppm/shap_vs_attention_by_position_it.png)

## Limiti

Una sola famiglia di processi (richieste di prestito di una banca olandese), due log. Il tetto sull'esito richiede probabilmente informazioni che nel log non ci sono, come dati sul cliente o il contenuto delle comunicazioni. Lo split temporale mostra un drift nel tempo, quindi un modello in produzione andrebbe monitorato e riaddestrato. Le spiegazioni non sono state valutate con analisti di processo reali.

## Contesto

Tesi di laurea magistrale in Ingegneria Informatica (Data Engineering & Analytics) all'Università di Modena e Reggio Emilia, relatore Prof. Franco Francia, anno accademico 2025/2026. Ho concluso la laurea a dicembre 2026, con otto mesi di anticipo, lavorando nel frattempo in OT Consulting. Qui sotto la versione consegnata, in italiano.
