import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from datetime import datetime
import io

# --- DONNÉES INITIALES ---
PRODUITS_INITIAUX = [
    {"nom": "Lingette nettoyante corporelle-Pack 80 u", "seuil": 4, "max": 8},
    {"nom": "Shampoing 'cheveux normaux' à l'unité", "seuil": 7, "max": 10},
    {"nom": "Après Shampoing à l'unité", "seuil": 6, "max": 8},
    {"nom": "Gel douche 'vanille/océan", "seuil": 17, "max": 20},
    {"nom": "Savon de Marseille-Pack 5 u", "seuil": 2, "max": 10},
    {"nom": "Crème protectrice à l'unité", "seuil": 2, "max": 6},
    {"nom": "Dentifrice à l'unité", "seuil": 1, "max": 3},
    {"nom": "Brosse à dents à l'unité", "seuil": 4, "max": 10},
    {"nom": "Brosse à cheveux à l'unité", "seuil": 5, "max": 20},
    {"nom": "Coupe ongle à l'unité", "seuil": 1, "max": 4},
    {"nom": "Peigne à l'unité", "seuil": 4, "max": 12},
    {"nom": "Protège slip-Pack 32 u", "seuil": 24, "max": 48},
    {"nom": "Déodorants à bille ou stick à l'unité", "seuil": 6, "max": 12},
    {"nom": "Mouchoires en papier-Pack 10 u", "seuil": 2, "max": 5},
    {"nom": "Serviettes hygiéniques nuit-Pack 14 u", "seuil": 2, "max": 5},
    {"nom": "Serviettes hygiéniques jour U-mince-Pack 14 u", "seuil": 2, "max": 6},
    {"nom": "Tampons U-absorbants-Pack 25 u", "seuil": 5, "max": 15},
    {"nom": "Coton tiges-pack 100 u", "seuil": 1, "max": 3},
    {"nom": "Baumes à lèvres à l'unité", "seuil": 1, "max": 3},
    {"nom": "Huile de coco à l'unité", "seuil": 1, "max": 4},
    {"nom": "lait corps Mixa intensif peaux mate-foncés à l'unité", "seuil": 3, "max": 10},
    {"nom": "Gel coiffant à l'unité", "seuil": 2, "max": 6},
    {"nom": "Brossette interdentaire", "seuil": 5, "max": 15},
    {"nom": "Brosse à dents spécifique appareil dentaire", "seuil": 1, "max": 4},
]

def creer_pdf_bytes(prenom, nom, stocks_saisis):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    date_now = datetime.now()

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "BON DE COMMANDE - HYGIÈNE & BIEN-ÊTRE")
    c.setFont("Helvetica", 11)
    c.drawString(50, height - 80, f"Date : {date_now.strftime('%d/%m/%Y à %H:%M')}")
    c.drawString(50, height - 100, f"Agent : {prenom} {nom.upper()}")
    c.line(50, height - 110, 550, height - 110)

    y = height - 140
    c.setFont("Helvetica-Bold", 10)
    c.drawString(60, y, "DESIGNATION")
    c.drawString(320, y, "RESTE")
    c.drawString(380, y, "MAX")
    c.drawString(460, y, "A COMMANDER")
    
    y -= 25
    for p in PRODUITS_INITIAUX:
        val = stocks_saisis[p["nom"]]
        a_commander = p["max"] - val if val <= p["seuil"] else 0
        
        c.setFillColor(colors.black)
        c.setFont("Helvetica", 10)
        c.drawString(60, y, p["nom"])
        c.drawString(330, y, str(val))
        c.drawString(390, y, str(p["max"]))
        
        if a_commander > 0:
            if val == 0: c.setFillColor(colors.red)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(480, y, f"+ {a_commander}")
        else:
            c.drawString(480, y, "-")
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50

    c.save()
    buffer.seek(0)
    return buffer

# --- INTERFACE WEB STREAMLIT ---
st.set_page_config(page_title="Gestion Stock Hygiène", page_icon="🧼")
st.title("🧼 Inventaire Hygiène")

with st.sidebar:
    st.header("Identification")
    prenom = st.selectbox("Prénom", ["Géraldine", "Collègue"])
    nom = st.text_input("Nom de famille")

st.info("Saisissez les quantités réelles en stock ci-dessous :")

stocks_saisis = {}
col1, col2, col3 = st.columns([3, 1, 1])

with col1: st.write("**Produit**")
with col2: st.write("**Réel**")
with col3: st.write("**Max**")

for p in PRODUITS_INITIAUX:
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        st.write(p["nom"])
    with c2:
        stocks_saisis[p["nom"]] = st.number_input("", min_value=0, max_value=100, value=0, key=p["nom"], label_visibility="collapsed")
    with c3:
        st.write(f"({p['max']})")

if st.button("Générer le Bon de Commande PDF", type="primary"):
    if not nom:
        st.error("Veuillez saisir votre nom dans la barre latérale.")
    else:
        pdf_data = creer_pdf_bytes(prenom, nom, stocks_saisis)
        st.download_button(
            label="📥 Télécharger le PDF",
            data=pdf_data,
            file_name=f"Commande_{prenom}_{datetime.now().strftime('%d-%m')}.pdf",
            mime="application/pdf"
        )