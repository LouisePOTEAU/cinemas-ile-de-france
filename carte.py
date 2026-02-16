import streamlit as st
import pandas as pd
import pydeck as pdk

# Configuration de la page
st.set_page_config(page_title="Cinémas d'Île-de-France", page_icon="🎬", layout="wide")

# Titre
st.title("🎬 Carte Interactive des Cinémas en Île-de-France")


# Chargement des données
@st.cache_data
def load_data():
    df = pd.read_csv(
        "les_salles_de_cinemas_en_ile-de-france.csv",
        sep=";",
        encoding="utf-8",
    )

    # Nettoyer et extraire les coordonnées GPS
    df["geo"] = df["geo"].str.strip()
    df[["latitude", "longitude"]] = df["geo"].str.split(",", expand=True)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

    # Supprimer les lignes sans coordonnées
    df = df.dropna(subset=["latitude", "longitude"])

    return df


df = load_data()

# Sidebar avec filtres
st.sidebar.header("Filtres")

# Filtre par département
departements = sorted(df["Département"].unique())
dept_selectionne = st.sidebar.multiselect(
    "Département(s)", options=departements, default=departements
)

# Filtre par Art et Essai
art_essai_options = ["Tous", "Oui", "Non"]
art_essai = st.sidebar.selectbox("Art et Essai", art_essai_options)

# Filtre par multiplexe
multiplexe_options = ["Tous", "Oui", "Non"]
multiplexe = st.sidebar.selectbox("Multiplexe", multiplexe_options)

# Filtre par nombre d'écrans
min_ecrans = st.sidebar.slider(
    "Nombre minimum d'écrans",
    min_value=int(df["écrans"].min()),
    max_value=int(df["écrans"].max()),
    value=int(df["écrans"].min()),
)

# Application des filtres
df_filtered = df[df["Département"].isin(dept_selectionne)]

if art_essai != "Tous":
    df_filtered = df_filtered[df_filtered["Art et Essai"] == art_essai.upper()]

if multiplexe != "Tous":
    df_filtered = df_filtered[df_filtered["Multiplexe"] == multiplexe.upper()]

df_filtered = df_filtered[df_filtered["écrans"] >= min_ecrans]

# Statistiques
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

# Préparation des données pour la carte
if len(df_filtered) > 0:
    # Définir la couleur selon le type de cinéma
    def get_color(row):
        if row["Multiplexe"] == "OUI":
            return [255, 0, 0, 160]  # Rouge pour multiplexe
        elif row["Art et Essai"] == "OUI":
            return [0, 128, 255, 160]  # Bleu pour Art et Essai
        else:
            return [0, 200, 0, 160]  # Vert pour autres

    df_filtered["color"] = df_filtered.apply(get_color, axis=1)

    # Taille selon le nombre d'écrans
    df_filtered["size"] = df_filtered["écrans"] * 30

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

    # Carte
    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            tooltip=tooltip,
            map_style="mapbox://styles/mapbox/light-v10",
        )
    )

    # Légende
    st.markdown("### Légende")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("🔴 **Multiplexe**")
    with col2:
        st.markdown("🔵 **Art et Essai**")
    with col3:
        st.markdown("🟢 **Autres cinémas**")

    st.markdown("*La taille des points représente le nombre d'écrans*")

    # Tableau des données
    st.markdown("### Détails des cinémas")
    columns_to_show = [
        "nom",
        "commune",
        "adresse",
        "écrans",
        "fauteuils",
        "Art et Essai",
        "Multiplexe",
        "entrées 2020",
    ]
    st.dataframe(
        df_filtered[columns_to_show].sort_values("écrans", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

    # Option de téléchargement
    csv = df_filtered.to_csv(index=False, sep=";").encode("utf-8")
    st.download_button(
        label="📥 Télécharger les données filtrées (CSV)",
        data=csv,
        file_name="cinemas_filtered.csv",
        mime="text/csv",
    )

else:
    st.warning("Aucun cinéma ne correspond aux filtres sélectionnés.")

# Footer
st.markdown("---")
st.markdown("*Source des données : Cinémas d'Île-de-France*")
