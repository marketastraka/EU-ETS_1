# -*- coding: utf-8 -*-
"""Společné pomůcky: státy EU, číselník činností (česky), základ názvu zařízení."""
import re
EU = "AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()

def stem(n):
    """název bez koncového čísla/označení bloku: 'Dow Benelux B.V. BKG 10' -> 'dow benelux b.v.'"""
    n = re.sub(r"[^\w. ]+", " ", str(n).lower()).strip()
    return re.sub(r"[\s]*(bkg|block|blok|unit|smr|line|ct|kotel)?[\s]*\d+[a-z]?\s*$", "", n).strip()

# číselník činností EUTL (list "activity codes") v češtině; staré kódy 1–9 odpovídají novým 20+
AKTIVITA = {1: "Spalování paliv (kotle, turbíny > 20 MW)", 2: "Rafinace minerálních olejů", 3: "Výroba koksu", 4: "Pražení a spékání rudy",
            5: "Výroba surového železa a oceli", 6: "Výroba cementového slínku nebo vápna", 7: "Výroba skla", 8: "Výroba keramiky pálením",
            9: "Výroba buničiny, papíru a lepenky", 20: "Spalování paliv (kotle, turbíny > 20 MW)", 21: "Rafinace minerálních olejů", 22: "Výroba koksu",
            23: "Pražení a spékání kovových rud", 24: "Výroba surového železa a oceli", 25: "Výroba a zpracování železných kovů",
            26: "Výroba primárního hliníku", 27: "Výroba sekundárního hliníku", 28: "Výroba a zpracování neželezných kovů", 29: "Výroba cementového slínku",
            30: "Výroba vápna, kalcinace dolomitu/magnezitu", 31: "Výroba skla", 32: "Výroba keramiky", 33: "Výroba minerální vlny",
            34: "Výroba sádry a sádrokartonu", 35: "Výroba buničiny", 36: "Výroba papíru a lepenky", 37: "Výroba sazí", 38: "Výroba kyseliny dusičné",
            39: "Výroba kyseliny adipové", 40: "Výroba glyoxalu a kyseliny glyoxylové", 41: "Výroba amoniaku", 42: "Výroba základních (objemových) chemikálií",
            43: "Výroba vodíku a syntézního plynu", 44: "Výroba sody a hydrogenuhličitanu sodného", 45: "Zachytávání skleníkových plynů (CCS)",
            46: "Doprava skleníkových plynů (CCS)", 47: "Ukládání skleníkových plynů (CCS)", 99: "Jiná činnost zařazená dobrovolně (opt-in, čl. 24)"}

