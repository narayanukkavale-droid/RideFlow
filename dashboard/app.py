import os
import time

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="RideFlow Dashboard", page_icon="🚕", layout="wide")
st.title("🚕 RideFlow - Live Fleet Monitoring")
st.caption("Stream processing runs on Apache Flink - open the Flink dashboard at http://localhost:8081")


def get(path):
    try:
        r = requests.get(f"{API_URL}{path}", timeout=5)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as error:
        st.error(f"API unavailable: {error}")
        return None


summary = get("/analytics/summary") or {"rides_by_status": {}, "drivers_by_status": {}}
rides = get("/rides/") or []
drivers = get("/drivers/") or []
metrics = get("/analytics/areas") or []

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total rides", len(rides))
c2.metric("Active rides", summary["rides_by_status"].get("ASSIGNED", 0) + summary["rides_by_status"].get("STARTED", 0))
c3.metric("Available drivers", summary["drivers_by_status"].get("AVAILABLE", 0))
c4.metric("Busy drivers", summary["drivers_by_status"].get("BUSY", 0))

left, right = st.columns(2)

with left:
    st.subheader("Ride requests per area (stream analytics)")
    if metrics:
        df = pd.DataFrame(metrics)
        st.bar_chart(df.groupby("area")["request_count"].sum())
    else:
        st.info("Waiting for analytics events...")

with right:
    st.subheader("Driver locations")
    if drivers:
        ddf = pd.DataFrame(drivers).rename(columns={"latitude": "lat", "longitude": "lon"})
        st.map(ddf[["lat", "lon"]])
        st.dataframe(ddf[["driver_name", "area", "status"]], use_container_width=True, hide_index=True)

st.subheader("Recent rides")
if rides:
    st.dataframe(
        pd.DataFrame(rides)[["ride_id", "passenger_name", "pickup_area", "drop_area", "driver_name", "status", "created_at"]].head(20),
        use_container_width=True,
        hide_index=True,
    )

time.sleep(3)
st.rerun()
