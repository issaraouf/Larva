# -*- coding: utf-8 -*-
"""
Created on Tue Apr 15 10:09:46 2025

@author: daniel
"""
import pandas as pd 
import numpy as np
import os

# le chemin d'accès où se trouvent les excel à analyser à inscrire dans r"..."
path = r"C:\Users\issa\Desktop\Nouveau dossier\Larval GtACR1\wt"

#%%
# Liste pour stocker les résultats
resultats = []

# Parcours des fichiers dans le dossier
for file in os.listdir(path):
    if file.endswith(".csv"):  # Assure-toi que ce sont des fichiers CSV
        full_path = os.path.join(path, file)
        
        # Lecture du fichier en sautant les 3 premières lignes
        fichier = pd.read_csv(full_path, skiprows=3)
        
        # Nom du fichier sans l'extension
        nom_fichier = os.path.splitext(file)[0]
        
        # Extraction des colonnes B et C (supposées être les colonnes d'index 1 et 2)
        x_head = fichier.iloc[:, 1]
        y_head = fichier.iloc[:, 2]
        x_thorax  = fichier.iloc[:, 4]
        y_thorax  = fichier.iloc[:, 5]
        x_abdomen = fichier.iloc[:, 7]
        y_abdomen = fichier.iloc[:, 8]
        
        # Moyennes des positions x et y pour chaque frame
        x_moyen = (x_head + x_thorax + x_abdomen) / 3
        y_moyen = (y_head + y_thorax + y_abdomen) / 3

        # Calcul des distances
        col_distance = np.sqrt((x_moyen - x_moyen.shift(1))**2 + (y_moyen - y_moyen.shift(1))**2)     #Correspond à la racine carrée du théorème de pythagore qui mesure une distance entre deux points successifs sur un plan x,y
        distance_tot = col_distance.sum()
        
        # Conversion en mm
        col_distance_mm = col_distance * 0.0164
        distance_com_tot = col_distance_mm.sum()

         # Vitesse moyenne 
        vitesse= (col_distance_mm / (1 / 30)).mean() #1/30s correspond à 33.33 ms, le temps qu'il y a entre deux images. Car toutes les vidéos sont enregistrées à 30 images par seconde.

        # Vitesse par frame
        vitesse_par_frame = col_distance_mm / (1 / 30)

        # Application du filtre directement : vitesse < 0.01 devient 0
        vitesse_filtrée = vitesse_par_frame.apply(lambda v: 0 if v < 0.1 else v)

        # Analyse des vitesses
        total_valeurs = len(vitesse_filtrée)
        nb_zeros = (vitesse_filtrée == 0).sum()
        nb_non_zeros = total_valeurs - nb_zeros

        pourcentage_zeros = nb_zeros / total_valeurs*100
        pourcentage_non_zeros = nb_non_zeros / total_valeurs*100
        moyenne_non_zeros = vitesse_filtrée[vitesse_filtrée != 0].mean()

         # Ajout des résultats à la liste
        resultats.append({
            "Fichier": nom_fichier,
            "Distance_totale": distance_tot,
            "Distance_totale_mm": distance_com_tot,
            "Vitesse_moyenne": vitesse,
            "%_de_0": pourcentage_zeros,
            "%_de_non_0": pourcentage_non_zeros,
            "Vélocité": moyenne_non_zeros
        })
#%%
# Création du DataFrame de résultats
df_resultats = pd.DataFrame(resultats)

# Sauvegarde dans un fichier CSV
chemin_resultats = os.path.join(path, "résultats.csv")
df_resultats.to_csv(chemin_resultats, index=False, encoding='utf-8-sig')

print(f"✅ Résultats enregistrés dans : {chemin_resultats}")
