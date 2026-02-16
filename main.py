"""
Application Streamlit - Carte Interactive des Cinémas d'Île-de-France

Ce script est le point d'entrée principal de l'application.
"""

import streamlit as st
from utils import load_data, apply_filters, prepare_map_data
from components import (
    display_sidebar_filters,
    display_statistics,
    display_map,
    display_legend,
    display_footer,
)


def main():
    """
    Fonction principale de l'application
    """
    # Configuration de la page
    st.set_page_config(
        page_title="Cinémas d'Île-de-France", page_icon="🎬", layout="wide"
    )

    # Titre
    st.title("🎬 Cinémas en Île-de-France")

    # Chargement des données avec cache
    @st.cache_data
    def get_data():
        return load_data("les_salles_de_cinemas_en_ile-de-france.csv")

    df = get_data()

    # Afficher les filtres dans la sidebar
    dept_selectionne, art_essai, multiplexe, min_ecrans = display_sidebar_filters(df)

    # Appliquer les filtres
    df_filtered = apply_filters(df, dept_selectionne, art_essai, multiplexe, min_ecrans)

    # Afficher les statistiques
    display_statistics(df_filtered)

    # Afficher la carte ou un message d'avertissement
    if len(df_filtered) > 0:
        # Préparer les données pour la carte
        df_map = prepare_map_data(df_filtered)

        # Afficher la carte
        display_map(df_map)

        # Afficher la légende
        display_legend()

    else:
        st.warning("Aucun cinéma ne correspond aux filtres sélectionnés.")

    # Afficher le footer
    display_footer()


if __name__ == "__main__":
    main()
