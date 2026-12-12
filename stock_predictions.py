import streamlit as st
import yfinance as yf
from datetime import datetime
from dateutil.relativedelta import relativedelta
from prophet import Prophet
from prophet.plot import plot_plotly
from plotly import graph_objs as go

START = (datetime.now() - relativedelta(years=10)).strftime("%Y-%m-%d")
TODAY = datetime.today().strftime("%Y-%m-%d")

st.title("Grier's Stock Prediction")

stocks = ("AAPL", "GOOG", "MSFT", "GME", "DKNG")
selected_stock = st.selectbox("Select TICKR for Prediction", stocks)
forecast_days = st.slider("# of Days to Predict Ahead...", 1, 30)


@st.cache
def load_data(ticker):
    data = yf.download(ticker, START, TODAY)
    return data.reset_index()

data_load_state = st.text("Load Data...")
data = load_data(selected_stock)
data_load_state.text("Loading data...done!")


def plot_raw_data(data):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=data["Date"], y=data["Open"], name="stock_open"))
    fig.add_trace(go.Scatter(x=data["Date"], y=data["Close"], name="stock_close"))
    fig.layout.update(title_text="Time Series Data", xaxis_rangeslider_visible=True)
    st.plotly_chart(fig)


def forecast_prices(data, days):
    training_data = data[["Date", "Close"]].rename(columns={"Date": "ds", "Close": "y"})
    model = Prophet()
    model.fit(training_data)
    future = model.make_future_dataframe(periods=days)
    return model, model.predict(future)


plot_raw_data(data)
model, forecast = forecast_prices(data, forecast_days)

st.subheader("Forecast Data")
forecast_table = forecast[["ds", "yhat"]].rename(columns={"ds": "Date", "yhat": "Predicted Value"})
st.write(forecast_table.set_index("Date").tail(forecast_days))
st.write(f"Forecast Data: {selected_stock}")
st.plotly_chart(plot_plotly(model, forecast))
