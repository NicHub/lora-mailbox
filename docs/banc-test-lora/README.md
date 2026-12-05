# Banc de test LoRa

Ce dossier décrit le montage et les séquences d’essai envisagés pour choisir les paramètres LoRa de la boite aux lettres. L’implémentation viendra plus tard, probablement dans un dépôt séparé.

## Montage

```mermaid
flowchart LR
    subgraph Maison
        RX1["RX1 · Pilote des essais"]
        RX0["RX0 · Récepteur réel"]
        RX1 -. "Coordination locale ou manuelle" .- RX0
    end

    subgraph Boite["Boite aux lettres"]
        TX1["TX1 · Configurateur distant"]
        TX0["TX0 · Émetteur réel"]
        TX1 -->|"Liaison locale : appliquer le profil et lancer l’essai"| TX0
    end

    RX1 -->|"LoRa · profil robuste fixe"| TX1
    TX0 -->|"LoRa · profil à tester"| RX0
```

Le profil de commande reste fixe pendant les essais. Seuls TX0 et RX0 adoptent le profil à tester.

## Séquence d’essai

```mermaid
sequenceDiagram
    box Maison
        participant RX1 as RX1 · Pilote
        participant RX0 as RX0 · Récepteur réel
    end
    box Boite aux lettres
        participant TX1 as TX1 · Configurateur
        participant TX0 as TX0 · Émetteur réel
    end

    loop Pour chaque profil à tester
        RX1->>RX0: Régler le profil et ouvrir la fenêtre d’écoute
        RX0-->>RX1: Prêt à recevoir
        RX1->>TX1: LoRa robuste : identifiant, profil et nombre de trames
        TX1->>TX0: Appliquer le profil et lancer l’essai
        loop Pour chaque trame prévue
            TX0->>RX0: Envoyer le payload de la boite
            Note right of RX0: Si la trame est reçue, relever le RSSI et le SNR
        end
        Note right of RX0: Clore le comptage à la fin de la fenêtre, même à zéro
        RX0-->>RX1: Bilan de réception de l’essai
    end
```

## Exploitation des résultats

- **Profils à comparer :** facteur d’étalement (SF), largeur de bande (BW), taux de codage (CR) et, si l’autonomie est un objectif, puissance d’émission.
- **Mesures :** nombre de trames effectivement émises, nombre de trames reçues, temps d’émission par trame, RSSI et SNR des trames reçues.
- **Vérification de l’émission :** le journal local de TX0 permet de distinguer un essai sans réception d’un essai qui n’a pas démarré. Un retour du bilan par TX1 sur la liaison robuste est une variante possible.
- **Choix du profil :** comparer les essais à conditions identiques et retenir le profil au temps d’émission le plus court parmi ceux qui atteignent le taux de réception visé.
