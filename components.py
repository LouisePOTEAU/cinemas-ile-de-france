"""
Composants d'interface pour l'application Streamlit
"""

import streamlit as st
import pydeck as pdk
from utils import legend_item


def display_sidebar_filters(df):
    """
    Affiche les filtres dans la sidebar

    Args:
        df (pd.DataFrame): DataFrame des cinémas

    Returns:
        tuple: (dept_selectionne, art_essai, multiplexe, min_ecrans)
    """
    st.sidebar.header("Filtres")

    # Filtre par département
    departements = sorted(df["Département"].unique())
    dept_selectionne = st.sidebar.multiselect(
        "Département(s)", options=departements, default=departements
    )

    # Filtre par Art et Essai
    art_essai = st.sidebar.checkbox("Art et Essai")

    # Filtre par multiplexe
    multiplexe = st.sidebar.checkbox("Multiplexe")

    # Filtre par nombre d'écrans
    min_ecrans = st.sidebar.slider(
        "Nombre minimum d'écrans",
        min_value=int(df["écrans"].min()),
        max_value=int(df["écrans"].max()),
        value=int(df["écrans"].min()),
    )

    return dept_selectionne, art_essai, multiplexe, min_ecrans


def display_statistics(df_filtered):
    """
    Affiche les statistiques en haut de la page

    Args:
        df_filtered (pd.DataFrame): DataFrame filtré
    """
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Cinémas affichés", len(df_filtered))

    with col2:
        st.metric("Écrans totaux", int(df_filtered["écrans"].sum()))

    with col3:
        st.metric("Fauteuils totaux", f"{int(df_filtered['fauteuils'].sum()):,}")

    with col4:
        if len(df_filtered) > 0:
            st.metric("Écrans moyen/cinéma", f"{df_filtered['écrans'].mean():.1f}")


def display_map(df_filtered):
    """
    Affiche la carte interactive avec les cinémas

    Args:
        df_filtered (pd.DataFrame): DataFrame filtré avec colonnes color et size
    """
    # Vue initiale centrée sur Paris
    view_state = pdk.ViewState(
        latitude=df_filtered["latitude"].mean(),
        longitude=df_filtered["longitude"].mean(),
        zoom=10,
        pitch=0,
    )

    # Layer pour les points
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df_filtered,
        get_position="[longitude, latitude]",
        get_color="color",
        get_radius="size",
        pickable=True,
        opacity=0.8,
        stroked=True,
        filled=True,
        radius_scale=1,
        radius_min_pixels=5,
        radius_max_pixels=50,
        line_width_min_pixels=1,
    )

    # Tooltip
    tooltip = {
        "html": "<b>{nom}</b><br/>"
        "📍 {adresse}<br/>"
        "🏙️ {commune}<br/>"
        "🎬 {écrans} écran(s)<br/>"
        "💺 {fauteuils} fauteuils<br/>"
        "🎭 Art et Essai: {Art et Essai}<br/>"
        "🎪 Multiplexe: {Multiplexe}",
        "style": {
            "backgroundColor": "steelblue",
            "color": "white",
            "fontSize": "12px",
            "padding": "10px",
            "borderRadius": "5px",
        },
    }

    # Afficher la carte
    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            tooltip=tooltip,
            map_style="mapbox://styles/mapbox/light-v10",
        )
    )


def display_legend():
    """
    Affiche la légende de la carte
    """
    st.markdown("### Légende")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            legend_item("(255, 0, 0, 0.8)", "Multiplexe"), unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            legend_item("(0, 128, 255, 0.8)", "Art et Essai"), unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            legend_item("(0, 200, 0, 0.8)", "Autres cinémas"), unsafe_allow_html=True
        )

    st.markdown("*La taille des points représente le nombre d'écrans*")


def display_footer():
    """
    Affiche le footer de l'application
    """
    st.markdown("---")
    st.markdown(
        "*Source des données : https://www.data.gouv.fr/datasets/les-salles-de-cinema-en-ile-de-france*"
    )
