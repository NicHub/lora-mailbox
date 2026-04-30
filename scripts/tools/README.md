# Limite de décharge

On va prendre 3700 mV comme limite de décharge

Equation de conversion batterie: Tension batterie (mV) = (10.805 * mesure Vgpio) + -55

# LoRa airtime

`scripts/tools/lora_airtime.py` calcule la duree theorique d'emission LoRa a partir d'un dictionnaire de parametres.

Le script contient un tableau de scenarios dans `main()`. Pour ajouter un cas, duplique simplement un dictionnaire dans ce tableau.

(3700 + 55) / 10.805 = 347.524 = 348
