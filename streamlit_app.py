import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import os

st.set_page_config(
    page_title="Spaceship Titanic Predictor",
    page_icon="🚀",
    layout="centered"
)



# ── KagglePro: Competition Banner

st.html(

    """<div style="background:linear-gradient(90deg,#0f3460,#16213e);border-left:4px solid #4fc3f7;color:#e0e0e0;padding:0.4rem 1rem;border-radius:4px;margin-bottom:0.6rem;font-size:0.85rem;">

    🏆 <a href="https://www.kaggle.com/competitions/spaceship-titanic" target="_blank" style="color:#4fc3f7;text-decoration:none;">Spaceship Titanic</a>

    &nbsp;|&nbsp; 📊 Binary Classification

    &nbsp;|&nbsp; Metric: <b>Accuracy</b>

    </div>"""

)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

@st.cache_resource
def load_model():
    path = os.path.join(MODEL_DIR, "best_model.pkl")
    if not os.path.exists(path):
        return None, None
    model = joblib.load(path)
    meta_path = os.path.join(MODEL_DIR, "model_meta.json")
    meta = {}
    if os.path.exists(meta_path):
        with open(meta_path) as f:
            meta = json.load(f)
    return model, meta

model, meta = load_model()

st.title("Spaceship Titanic Transport Predictor")

# ── KagglePro: About Expander

with st.expander("ℹ️ About this Competition"):

    st.markdown(

        """

        **Competition:** [Spaceship Titanic](https://www.kaggle.com/competitions/spaceship-titanic)  \n

        **Type:** Binary Classification &nbsp;|&nbsp; **Metric:** Accuracy  \n


        Uzay yolculuğunda yolcuların alternatif boyuta ışınlanıp ışınlanmadığını tahmin ediyoruz.


        > *Submission bu uygulama üzerinden değil; `outputs/` klasöründeki CSV dosyasıyla yapılmaktadır.*

        """

    )

st.markdown(
    "Predict whether a passenger was transported to an alternate dimension during the "
    "Spaceship Titanic's encounter with a spacetime anomaly."
)

if model is None:
    st.error("Model not found. Please run `solution.ipynb` first.")
    st.stop()

if meta:
    st.info(
        f"Model: **{meta.get('model_name', '?')}** | "
        f"CV Accuracy: **{meta.get('cv_accuracy', 0):.4f}**"
    )

st.subheader("Passenger Details")
col1, col2 = st.columns(2)

with col1:
    home_planet = st.selectbox("Home Planet", ["Earth", "Mars", "Europa", "Unknown"])
    cryo_sleep  = st.checkbox("In CryoSleep?", value=False)
    destination = st.selectbox("Destination", ["TRAPPIST-1e", "55 Cancri e", "PSO J318.5-22"])
    age         = st.number_input("Age", 0, 100, 28)
    vip         = st.checkbox("VIP Passenger?", value=False)

with col2:
    cabin_deck = st.selectbox("Cabin Deck", ["A", "B", "C", "D", "E", "F", "G", "T", "Unknown"])
    cabin_side = st.selectbox("Cabin Side", ["P", "S", "Unknown"])
    cabin_num  = st.number_input("Cabin Number", -1, 2000, 100)
    group_size = st.number_input("Group Size", 1, 10, 1)

st.subheader("Spending (in Galactic Credits)")
col3, col4, col5 = st.columns(3)
with col3:
    room_service  = st.number_input("Room Service", 0.0, 20000.0, 0.0, step=10.0)
    food_court    = st.number_input("Food Court", 0.0, 30000.0, 0.0, step=10.0)
with col4:
    shopping_mall = st.number_input("Shopping Mall", 0.0, 25000.0, 0.0, step=10.0)
    spa           = st.number_input("Spa", 0.0, 25000.0, 0.0, step=10.0)
with col5:
    vr_deck       = st.number_input("VR Deck", 0.0, 25000.0, 0.0, step=10.0)

# Derived
total_spend     = room_service + food_court + shopping_mall + spa + vr_deck
log_total_spend = np.log1p(total_spend)
has_spend       = int(total_spend > 0)
cryo_int        = int(cryo_sleep)
vip_int         = int(vip)
cryo_and_spend  = int(cryo_sleep and total_spend > 0)

# Age group
age_val = float(age)
if age_val <= 12:
    age_group = "Child"
elif age_val <= 18:
    age_group = "Teen"
elif age_val <= 35:
    age_group = "YoungAdult"
elif age_val <= 60:
    age_group = "Adult"
else:
    age_group = "Senior"

st.markdown(
    f"**Derived:** TotalSpend = {total_spend:,.0f} credits | "
    f"HasSpend = {bool(has_spend)} | AgeGroup = {age_group}"
)

if st.button("Predict Transport", type="primary"):
    input_df = pd.DataFrame([{
        "Age":            age_val,
        "CabinNum":       cabin_num,
        "GroupSize":      group_size,
        "RoomService":    room_service,
        "FoodCourt":      food_court,
        "ShoppingMall":   shopping_mall,
        "Spa":            spa,
        "VRDeck":         vr_deck,
        "TotalSpend":     total_spend,
        "LogTotalSpend":  log_total_spend,
        "HasSpend":       has_spend,
        "CryoSleep":      cryo_int,
        "VIP":            vip_int,
        "CryoAndSpend":   cryo_and_spend,
        "HomePlanet":     home_planet,
        "Destination":    destination,
        "Deck":           cabin_deck,
        "Side":           cabin_side,
        "AgeGroup":       age_group,
    }])

    prediction = model.predict(input_df)[0]

    try:
        proba = model.predict_proba(input_df)[0]
        transport_prob = proba[1]
        has_proba = True
    except Exception:
        has_proba = False

    st.divider()
    st.subheader("Prediction Result")

    if prediction == 1:
        st.success("TRANSPORTED to alternate dimension!")
    else:
        st.error("NOT TRANSPORTED — still in this dimension.")

    if has_proba:
        st.metric("Transport Probability", f"{transport_prob:.1%}")
        st.progress(float(transport_prob))

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total Spend", f"{total_spend:,.0f} cr")
    col_b.metric("CryoSleep", str(cryo_sleep))
    col_c.metric("Age Group", age_group)

with st.sidebar:
    st.header("About")
    st.markdown("""
    **Competition**: Spaceship Titanic
    **Platform**: Kaggle
    **Metric**: Accuracy

    **Key Insights**:
    - CryoSleep passengers are much more likely transported
    - Europa passengers have higher transport rates
    - High spending correlates with NOT being transported
    - Children have high transport rates
    """)
    st.header("Engineered Features")
    st.markdown("""
    - Cabin → Deck / CabinNum / Side
    - TotalSpend (sum of all amenities)
    - HasSpend (binary flag)
    - LogTotalSpend (log-scaled spend)
    - GroupId / GroupSize from PassengerId
    - AgeGroup (Child/Teen/YoungAdult/Adult/Senior)
    - CryoAndSpend (anomaly indicator)
    """)

# ── KagglePro: Footer
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:gray;font-size:0.75rem;padding:0.3rem;'>"
    "📁 <code>03_SpaceshipTitanic_CLS</code> &nbsp;|&nbsp; "
    "<a href='https://www.kaggle.com/competitions/spaceship-titanic' target='_blank' style='color:#4fc3f7;'>"
    "Kaggle Competition</a> &nbsp;|&nbsp; "
    "Metric: Accuracy"
    "</div>",
    unsafe_allow_html=True,
)
