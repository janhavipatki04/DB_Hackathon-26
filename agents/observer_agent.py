import datetime
from typing import List
import streamlit as st


class ObserverAgent:
    """
    Observer Agent responsible exclusively for timestamped logging in Streamlit Session State.
    Performs NO business logic.
    """

    SESSION_KEY = "observer_logs"

    def __init__(self):
        if self.SESSION_KEY not in st.session_state:
            st.session_state[self.SESSION_KEY] = []

    def log(self, message: str) -> None:
        """Record a log message with a HH:MM:SS timestamp."""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"{timestamp} {message}"
        st.session_state[self.SESSION_KEY].append(log_entry)

    def get_logs(self) -> List[str]:
        """Return list of recorded log strings."""
        return st.session_state.get(self.SESSION_KEY, [])

    def clear_logs(self) -> None:
        """Reset logs in session state."""
        st.session_state[self.SESSION_KEY] = []
