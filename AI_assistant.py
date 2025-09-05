import os ## Acess enviornment Variables and file path
import streamlit as st ## Streamlit for UI
from langchain_groq import ChatGroq
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate


st.set_page_config(
    page_title="AI Travel Assistant",
    page_icon="🌎",
    layout="wide"

)
st.title("🌎 AI Travel Assistant")
st.caption("Build with streamlit + Groq + Langchain")

## Sidebar


st.sidebar.header("📝User Guide", divider="rainbow")
st.sidebar.markdown("""
        
-  Add Your **Groq API Key** below.
-  Fill in Your **Trip Details**(City, Dates, Budget, Preferences - optional).
- Click on **Generate Itinerary** to get your personalized plan.
- Download your itinerary as **.txt** file.
        
💡 **More details you provide, better the itinerary will be**!

""")
groq_key = st.sidebar.text_input("Groq API Key", type="password")




with st.sidebar:
    st.subheader("🛫 Trip Details")
    city = st.text_input("Destination City", "Istanbul")
    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")
    days = st.number_input("Trip Duration (days)", 1,30,5)
    budget = st.number_input("Budget (USD)",100,10000,1500)
    nationality = st.text_input("Your Nationality", "Pakistan")

    with st.expander("More preferences(Optional)"):
        use_more = st.checkbox("Enable More Preferences")

        if use_more:
            travelers = st.number_input("Number of Travelers",1,10,2)
            trip_type = st.radio("Trip Type",['Leisure','Business','Family','Adventure'])
            accommodation = st.selectbox("Accommodation",['Budget Hotel','Mid-range','Luxury','Airbnb'])
            food_pref = st.multiselect("Food Preferences",['Halal','Vegetarian','Vegan','Street Food','Fine Dining'], default=['Halal'])
            transport = st.radio("Prefered Transport",['Public Transport','Taxi/Ride-sharing','Car Rental','Walking'])
            preferences = st.text_area("Other Preferences",'Culture, Shopping, Nightlife')
            special = st.text_area("Special Requirements", 'Kid-friendly, Wheelchair access')
            currency= st.selectbox("Currency for Budget",['USD','PKR','EUR','GBP'], index=0)
        else:
            travelers=""
            trip_type=""
            accommodation=""
            food_pref=""
            transport=""
            preferences=""
            special=""
            currency="USD"



trip_inputs={
    "city" : city,
    "start_date": str(start_date),
    "end_date": str(end_date),
    "days": days,
    "budget": budget,
    "nationality": nationality,
    "travelers":travelers,
    "trip_type": trip_type,
    "accommodation":accommodation,
    "food_pref":", ".join(food_pref) if food_pref else "Not Specified",
    "transport":transport,
    "special": special if special.strip() else None,
    "currency":currency,
}



if not groq_key:
    st.warning("⚠️ Please enter your Groq API Key to unlock travel planner.")
    st.stop()

## Prompting

prompt_template = PromptTemplate(
    input_variables=list(trip_inputs.keys()),
    template="""
    You are an AI Travel Assistant.
    plan a realistic trip based on the following details:


    Destination: {city}
    Travel Dates: {start_date} to {end_date} ({days} days)
    Budget: {budget} {currency}
    Nationality: {nationality}


    Preferences:
    - Travelers: {travelers}
    - Trip Type: {trip_type}
    - Accommodation: {accommodation}
    - Food: {food_pref} 
    - Transport: {transport}
    - Special Requirements: {special}


    RULES:
    1. Use realistic 2025 travel prices:
        - If the budget is too low, clearly explain the limitations and suggest only affordable/free options.
        - If the budget is too high, suggest premium experiences.
    2. if there is a mismatch (e.g, luxury hotel but very low budget), explain it to the user
    and suggest practical alternatives.
    3. Always show prices in local currency + user's chosen currency({currency}).
    4. Never suggest something that is impossible with the given budget.
    5. Provide a clear cost breakdown so the user can see how money is being spent.

    OUTPUT:
    - A day-by-day itinerary
    - Must -see attractions
    - Food spots
    - Travel tips
    - Cost breakdown with realistic adjustments according to the budget
"""
)

llm = ChatGroq(api_key=groq_key, model="gemma2-9b-it", temperature=0.3)
chain = LLMChain(prompt=prompt_template,llm=llm)

response = "" 
 ## Add button to control execution
if st.button("✨ Generate Iteneriary"):
    response = chain.run(**trip_inputs)
    st.subheader("🧳 Your Personalized Itinerary")
    st.write(response)

## Download button
if response:
    st.download_button(
        label="⬇️ Download Itinerary",
        data=response,
        file_name="itinerary.txt",
        mime="text/plain"
)