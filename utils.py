"""
Fonctions utilitaires pour l'application Cinémas d'Île-de-France
"""

import pandas as pd


def load_data(filepath):
    """
    Charge et nettoie les données des cinémas

    Args:
        filepath (str): Chemin vers le fichier CSV

    Returns:
        pd.DataFrame: DataFrame nettoyé avec coordonnées GPS
    """
    df = pd.read_csv(filepath, sep=";", encoding="utf-8")

    # Nettoyer et extraire les coordonnées GPS
    df["geo"] = df["geo"].str.strip()
    df[["latitude", "longitude"]] = df["geo"].str.split(",", expand=True)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

    # Supprimer les lignes sans coordonnées
    df = df.dropna(subset=["latitude", "longitude"])

    return df


def get_color(row):
    """
    Détermine la couleur du point selon le type de cinéma

    Args:
        row: Ligne du DataFrame

    Returns:
        list: Couleur RGBA [R, G, B, A]
    """
    if row["Multiplexe"] == "OUI":
        return [255, 0, 0, 160]  # Rouge pour multiplexe
    elif row["Art et Essai"] == "OUI":
        return [0, 128, 255, 160]  # Bleu pour Art et Essai
    else:
        return [0, 200, 0, 160]  # Vert pour autres


def apply_filters(df, dept_selectionne, art_essai, multiplexe, min_ecrans):
    """
    Applique les filtres sélectionnés au DataFrame

    Args:
        df (pd.DataFrame): DataFrame original
        dept_selectionne (list): Liste des départements sélectionnés
        art_essai (bool): Filtre Art et Essai
        multiplexe (bool): Filtre Multiplexe
        min_ecrans (int): Nombre minimum d'écrans

    Returns:
        pd.DataFrame: DataFrame filtré
    """
    df_filtered = df[df["Département"].isin(dept_selectionne)]

    if art_essai:
        df_filtered = df_filtered[df_filtered["Art et Essai"] == "OUI"]

    if multiplexe:
        df_filtered = df_filtered[df_filtered["Multiplexe"] == "OUI"]

    df_filtered = df_filtered[df_filtered["écrans"] >= min_ecrans]

    return df_filtered


def prepare_map_data(df_filtered):
    """
    Prépare les données pour l'affichage sur la carte

    Args:
        df_filtered (pd.DataFrame): DataFrame filtré

    Returns:
        pd.DataFrame: DataFrame avec colonnes color et size ajoutées
    """
    df_filtered = df_filtered.copy()

    # Définir la couleur selon le type de cinéma
    df_filtered["color"] = df_filtered.apply(get_color, axis=1)

    # Taille selon le nombre d'écrans
    df_filtered["size"] = df_filtered["écrans"] * 30

    return df_filtered


def legend_item(color_rgb, label):
    """
    Génère le HTML pour un élément de légende

    Args:
        color_rgb (str): Couleur au format "(R, G, B, A)"
        label (str): Texte de la légende

    Returns:
        str: Code HTML pour l'élément de légende
    """
    return f"""
        <div style="display:flex; align-items:center; margin-bottom:5px;">
            <span style="display:inline-block; width:20px; height:20px; 
                  background-color:rgba{color_rgb}; border-radius:50%; 
                  margin-right:10px; border:1px solid rgba(0,0,0,0.3);"></span>
            <span><b>{label}</b></span>
        </div>
    """
