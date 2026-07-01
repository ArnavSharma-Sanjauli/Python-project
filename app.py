# Import the required libraries: Streamlit for UI, Pandas for data processing, and Requests for API calls
import streamlit as st
import pandas as pd
import requests

# Configure page settings to set the title, tab icon, and wide page layout
st.set_page_config(
    page_title="Simple Data Analyzer",
    page_icon="📊",
    layout="wide"
)

# Apply custom CSS styling to make the app look clean, premium, and highly readable in any mode
st.markdown("""
<style>
    /* Import modern Inter font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Apply Inter font globally to all text elements */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Inter', sans-serif !important;
    }

    /* Create a beautiful gradient header for the app title */
    .app-title {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        text-align: center;
        margin-top: 10px;
        margin-bottom: 5px;
    }

    /* Subtitle styling under the header */
    .app-subtitle {
        color: #64748b;
        font-size: 1.1rem;
        text-align: center;
        margin-bottom: 30px;
        font-weight: 400;
    }

    /* Custom styling for the tabs container to blend with dark/light themes */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: rgba(15, 23, 42, 0.05);
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(0, 0, 0, 0.05);
    }
    
    /* Make tab labels clean and well-spaced */
    .stTabs [data-baseweb="tab"] {
        height: 45px;
        border-radius: 8px;
        color: #64748b;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.2s ease-in-out;
        padding: 0 24px;
        border: none !important;
    }

    /* Hover effect for tab labels */
    .stTabs [data-baseweb="tab"]:hover {
        color: #1e293b;
        background-color: rgba(0, 0, 0, 0.03);
    }

    /* Styled selected active tab */
    .stTabs [aria-selected="true"] {
        background-color: #3b82f6 !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.25);
    }

    /* Stylize metric cards with cards format */
    div[data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(0, 0, 0, 0.08);
        border-radius: 12px;
        padding: 18px 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02), 0 2px 4px -2px rgba(0, 0, 0, 0.02);
        transition: transform 0.2s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
    }

    /* Customize metric values */
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 700 !important;
        color: #3b82f6 !important;
    }

    /* Hide standard deploy buttons or headers to clean up the workspace */
    header {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Render the styled app title and subtitle
st.markdown('<div class="app-title">📊 Simple Data Analyzer</div>', unsafe_allow_html=True)
st.markdown('<div class="app-subtitle">A premium automated data processing and real-time weather platform</div>', unsafe_allow_html=True)

# Create two tabs: "CSV Data Analyzer" and "Live Weather"
tab1, tab2 = st.tabs(["CSV Data Analyzer", "Live Weather"])

# =====================================================================
# TAB 1: CSV DATA ANALYZER
# =====================================================================
with tab1:
    st.write("### 📁 CSV Upload & Dataset Preview")
    st.write("Upload any CSV file to inspect its dimensions, missing values, statistics, and trends.")

    # 1. File uploader to let users upload any CSV file
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

    # 2. Check if a file is uploaded; if not, prompt the user to upload one (no automatic loading of default demo data)
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
        except Exception as e:
            st.error(f"Error reading the uploaded file: {e}")
            df = None
    else:
        df = None
        st.info("Please upload a CSV file above to begin the data analysis.")

    # Perform analysis and visualization if a dataset is loaded
    if df is not None:
        # 3. Display first 5 rows of the loaded dataset
        st.write("#### First 5 Rows of Data")
        st.dataframe(df.head(5), use_container_width=True)

        # 3. Calculate and show the dimensions (number of rows and columns) of the dataset
        st.write("#### Data Dimensions")
        col_rows, col_cols = st.columns(2)
        with col_rows:
            st.metric("Total Rows", df.shape[0])
        with col_cols:
            st.metric("Total Columns", df.shape[1])

        # 3. Calculate and display the count of missing (null/empty) values in each column
        st.write("#### Missing Values by Column")
        missing_values = df.isnull().sum()
        missing_df = pd.DataFrame({"Column Name": missing_values.index, "Missing Count": missing_values.values})
        st.dataframe(missing_df, use_container_width=True, hide_index=True)

        # 3. Output the summary statistics table for all columns using describe()
        st.write("#### Basic Statistics (Describe)")
        st.dataframe(df.describe(include='all' if df.select_dtypes(include='number').empty else None), use_container_width=True)

        # 4. Add dropdown selectors for category, numeric, and date columns without hardcoding values
        st.write("### ⚙️ Configure Visualization Charts")
        
        # Detect numeric columns dynamically so that only valid column names are offered for numeric analysis
        numeric_cols = df.select_dtypes(include='number').columns

        if len(numeric_cols) > 0:
            # Display dropdowns side-by-side using columns
            sel_col1, sel_col2, sel_col3 = st.columns(3)

            with sel_col1:
                # Dropdown for selecting category column from all available columns
                category_col = st.selectbox("Pick a category column", list(df.columns))

            with sel_col2:
                # Dropdown for selecting number column from detected numeric columns only
                number_col = st.selectbox("Pick a number column to analyze", list(numeric_cols))

            with sel_col3:
                # Dropdown for selecting date column from all columns with a default "None" option
                date_options = ["None"] + list(df.columns)
                date_col = st.selectbox("Pick a date column (optional)", date_options, index=0)

            # 5. Generate and display the bar chart and optional line chart
            st.write("### 📈 Data Visualizations")

            # Generate Bar Chart: sum of selected numeric column grouped by selected category column (top 10 categories)
            st.write(f"**Bar Chart: Sum of {number_col} grouped by {category_col} (Top 10)**")
            bar_data = df.groupby(category_col)[number_col].sum().nlargest(10)
            
            # Resolve column naming conflicts to prevent "ValueError: cannot insert ID, already exists" in st.bar_chart
            bar_val_col = f"Sum of {number_col}" if category_col == number_col else "Total Sum"
            bar_df = bar_data.reset_index(name=bar_val_col)
            
            st.bar_chart(bar_df, x=category_col, y=bar_val_col)

            # Generate Line Chart: sum of selected numeric column grouped by selected date column
            # Only display this line chart if the date selection is not "None"
            if date_col != "None":
                st.write(f"**Line Chart: Sum of {number_col} grouped by {date_col} (Chronological)**")
                line_data = df.groupby(date_col)[number_col].sum().sort_index()
                
                # Resolve column naming conflicts to prevent "ValueError: cannot insert ID, already exists" in st.line_chart
                line_val_col = f"Sum of {number_col}" if date_col == number_col else "Total Sum"
                line_df = line_data.reset_index(name=line_val_col)
                
                st.line_chart(line_df, x=date_col, y=line_val_col)
        else:
            st.warning("No numeric columns found in the loaded dataset. Charts cannot be generated.")


# =====================================================================
# TAB 2: LIVE WEATHER
# =====================================================================
with tab2:
    st.write("### 🌦️ Live Weather Tracker")
    st.write("Fetch real-time weather details for any city in the world using a live public API.")

    # 1. Dictionary storing 5 Indian cities with their respective coordinates (latitude and longitude)
    cities = {
        "Delhi": {"lat": 28.6139, "lon": 77.2090},
        "Mumbai": {"lat": 19.0760, "lon": 72.8777},
        "Chennai": {"lat": 13.0827, "lon": 80.2707},
        "Kolkata": {"lat": 22.5726, "lon": 88.3639},
        "Bengaluru": {"lat": 12.9716, "lon": 77.5946}
    }

    # Added interactive selector for teacher presentation (Preset list vs Live Search)
    weather_mode = st.radio("Select Weather Input Mode", ["Use Preset Indian Cities", "Live City Search (Type Any City)"], horizontal=True)

    lat, lon, display_name = None, None, None

    if weather_mode == "Use Preset Indian Cities":
        # 2. Selectbox dropdown to pick a city from the list of keys
        selected_city = st.selectbox("Select a city", list(cities.keys()))
        if selected_city:
            city_coords = cities[selected_city]
            lat = city_coords["lat"]
            lon = city_coords["lon"]
            display_name = selected_city
    else:
        # Live Search: Input box to type any city name in the world
        search_query = st.text_input("Type any city name (e.g. London, Shimla, New York, Tokyo)", value="Shimla")
        if search_query:
            # Query the free geocoding API live to fetch latitude and longitude for the typed name
            geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={search_query}&count=1"
            try:
                geo_resp = requests.get(geocode_url, timeout=10)
                if geo_resp.status_code == 200:
                    geo_data = geo_resp.json()
                    results = geo_data.get("results", [])
                    if results:
                        location = results[0]
                        lat = location.get("latitude")
                        lon = location.get("longitude")
                        city_name = location.get("name")
                        country = location.get("country", "")
                        display_name = f"{city_name}, {country}" if country else city_name
                        st.success(f"Resolved coordinates: {lat}, {lon} for {display_name}")
                    else:
                        st.error(f"Could not find coordinates for '{search_query}'. Please verify spelling.")
                else:
                    st.error("Location lookup service is currently unavailable.")
            except Exception as e:
                st.error("Failed to connect to location lookup service.")

    # 3. Retrieve coordinates and query the free Open-Meteo public API when coordinates are available
    if lat is not None and lon is not None:
        api_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"

        # 6. Call the API inside a try-except block to gracefully handle failures (no connection, etc.)
        try:
            response = requests.get(api_url, timeout=10)
            
            # Verify if the API request was successful
            if response.status_code == 200:
                weather_data = response.json()
                current_weather = weather_data.get("current_weather", {})

                if current_weather:
                    # 4. Retrieve temperature (Celsius) and windspeed values from the payload
                    temp = current_weather.get("temperature")
                    windspeed = current_weather.get("windspeed")

                    # 5. Define temperature classification using simple if/else logic
                    if temp > 30:
                        temp_status = "🔥 Hot"
                    elif 15 <= temp <= 30:
                        temp_status = "😊 Pleasant"
                    else:
                        temp_status = "❄️ Cold"

                    # 4. Display the temperature, classification, and windspeed details in a clean column display
                    st.write(f"### Current Weather in {display_name}")
                    w_col1, w_col2, w_col3 = st.columns(3)
                    with w_col1:
                        st.metric("Temperature", f"{temp} °C")
                    with w_col2:
                        st.metric("Feels Like", temp_status)
                    with w_col3:
                        st.metric("Wind Speed", f"{windspeed} km/h")
                else:
                    st.error("Weather details are missing from the response payload. Please try again.")
            else:
                st.error(f"Error fetching data from API (HTTP Status Code: {response.status_code}).")
        except Exception as e:
            # Graceful error handling in case of offline status or failed network requests
            st.error("Unable to connect to the weather service. Please check your internet connection and try again.")
