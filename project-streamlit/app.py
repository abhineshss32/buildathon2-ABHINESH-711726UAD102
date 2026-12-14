import json
import random
import time
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Movie & Series Mood Picker", page_icon="🎬", layout="wide")

WATCHLIST_FILE = Path("watchlist.json")
CATALOGUE_FILE = Path("catalogue.json")

DEFAULT_CATALOGUE = [
    {"title": "Maharaja", "type": "Movie", "mood": "Thriller", "runtime": 141, "language": "Tamil", "ott": "Netflix", "rating": 8.5},
    {"title": "Meiyazhagan", "type": "Movie", "mood": "Feel-Good", "runtime": 158, "language": "Tamil", "ott": "Netflix", "rating": 8.4},
    {"title": "Vikram", "type": "Movie", "mood": "Action", "runtime": 175, "language": "Tamil", "ott": "JioHotstar", "rating": 8.3},
    {"title": "Panchayat", "type": "Series", "mood": "Feel-Good", "runtime": 35, "language": "Hindi", "ott": "Prime Video", "rating": 8.9},
    {"title": "12th Fail", "type": "Movie", "mood": "Drama", "runtime": 147, "language": "Hindi", "ott": "JioHotstar", "rating": 8.9},
    {"title": "Farzi", "type": "Series", "mood": "Thriller", "runtime": 55, "language": "Hindi", "ott": "Prime Video", "rating": 8.4},
    {"title": "Aavesham", "type": "Movie", "mood": "Comedy", "runtime": 155, "language": "Malayalam", "ott": "Prime Video", "rating": 7.9},
    {"title": "Manjummel Boys", "type": "Movie", "mood": "Thriller", "runtime": 135, "language": "Malayalam", "ott": "JioHotstar", "rating": 8.2},
    {"title": "Premalu", "type": "Movie", "mood": "Feel-Good", "runtime": 156, "language": "Malayalam", "ott": "JioHotstar", "rating": 7.8},
    {"title": "Eega", "type": "Movie", "mood": "Action", "runtime": 145, "language": "Telugu", "ott": "JioHotstar", "rating": 7.7},
    {"title": "Hi Nanna", "type": "Movie", "mood": "Feel-Good", "runtime": 155, "language": "Telugu", "ott": "Netflix", "rating": 8.2},
    {"title": "Dark", "type": "Series", "mood": "Mind-Bending", "runtime": 55, "language": "English", "ott": "Netflix", "rating": 8.7},
    {"title": "Inception", "type": "Movie", "mood": "Mind-Bending", "runtime": 148, "language": "English", "ott": "Prime Video", "rating": 8.8},
    {"title": "Brooklyn Nine-Nine", "type": "Series", "mood": "Comedy", "runtime": 22, "language": "English", "ott": "Netflix", "rating": 8.4},
    {"title": "Scam 1992", "type": "Series", "mood": "Drama", "runtime": 55, "language": "Hindi", "ott": "SonyLIV", "rating": 9.3},
]


def load_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def save_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


# Initialize session state
if "catalogue" not in st.session_state:
    st.session_state.catalogue = load_json(CATALOGUE_FILE, DEFAULT_CATALOGUE)
if "watchlist" not in st.session_state:
    st.session_state.watchlist = load_json(WATCHLIST_FILE, [])
if "picked" not in st.session_state:
    st.session_state.picked = None


def add_to_watchlist(item):
    if not any(w["title"] == item["title"] for w in st.session_state.watchlist):
        st.session_state.watchlist.append(item)
        save_json(WATCHLIST_FILE, st.session_state.watchlist)
        st.toast(f"Added '{item['title']}' to your watchlist!")
    else:
        st.toast(f"'{item['title']}' is already in your watchlist.")


def remove_from_watchlist(title):
    st.session_state.watchlist = [w for w in st.session_state.watchlist if w["title"] != title]
    save_json(WATCHLIST_FILE, st.session_state.watchlist)


# --- Sidebar Filters ---
st.sidebar.header("Filter Tonight's Watch")

catalogue = st.session_state.catalogue
all_moods = sorted({m["mood"] for m in catalogue})
all_langs = sorted({m["language"] for m in catalogue})
all_otts = sorted({m["ott"] for m in catalogue})

content_type = st.sidebar.radio("Format", ["All", "Movie", "Series"], horizontal=True)
selected_moods = st.sidebar.multiselect("Mood", all_moods, default=all_moods)
selected_langs = st.sidebar.multiselect("Language", all_langs, default=all_langs)
selected_otts = st.sidebar.multiselect("OTT Platform", all_otts, default=all_otts)
max_runtime = st.sidebar.slider("Max Runtime (mins / episode)", 20, 210, 180, step=5)

filtered = [
    item for item in catalogue
    if (content_type == "All" or item["type"] == content_type)
    and item["mood"] in selected_moods
    and item["language"] in selected_langs
    and item["ott"] in selected_otts
    and item["runtime"] <= max_runtime
]

# --- Main Layout ---
st.title("Movie & Series Mood Picker")
tab_pick, tab_watchlist, tab_add = st.tabs([
    f"Tonight's Picker ({len(filtered)} matches)",
    f"My Watchlist ({len(st.session_state.watchlist)})",
    "Add Custom Title",
])

# --- Tab 1: Randomizer & Matches ---
with tab_pick:
    col_spin, col_info = st.columns([1, 2], vertical_alignment="center")

    with col_spin:
        spin_clicked = st.button("Spin the Picker", type="primary", use_container_width=True, disabled=not filtered)
        st.caption(f"{len(filtered)} titles match your current filters.")

    with col_info:
        slot = st.empty()
        if spin_clicked and filtered:
            for _ in range(10):
                temp = random.choice(filtered)
                slot.info(f"Spinning... **{temp['title']}** ({temp['language']} • {temp['ott']})")
                time.sleep(0.07)
            st.session_state.picked = random.choice(filtered)

        picked = st.session_state.picked
        if picked:
            with slot.container(border=True):
                st.subheader(f"{picked['title']} ({picked['type']})")
                st.write(
                    f"**Mood:** {picked['mood']}  |  **Language:** {picked['language']}  |  "
                    f"**OTT:** {picked['ott']}  |  **Runtime:** {picked['runtime']} min  |  **Rating:** {picked['rating']}/10"
                )
                if st.button("Save to Watchlist", key="save_picked"):
                    add_to_watchlist(picked)

    st.divider()
    st.subheader("All Matching Titles")
    if not filtered:
        st.warning("No titles match your filters. Try widening the runtime or mood selection.")
    else:
        for idx, item in enumerate(filtered):
            c1, c2, c3 = st.columns([4, 3, 1.5], vertical_alignment="center")
            c1.markdown(f"**{item['title']}** ({item['type']}) — {item['rating']}/10")
            c2.caption(f"{item['mood']} • {item['language']} • {item['ott']} • {item['runtime']} min")
            if c3.button("+ Watchlist", key=f"add_{idx}"):
                add_to_watchlist(item)

# --- Tab 2: Watchlist ---
with tab_watchlist:
    if not st.session_state.watchlist:
        st.info("Your watchlist is empty. Spin the picker or add a title from the list.")
    else:
        for idx, item in enumerate(st.session_state.watchlist):
            c1, c2, c3 = st.columns([4, 3, 1.5], vertical_alignment="center")
            c1.markdown(f"**{item['title']}** ({item['type']})")
            c2.caption(f"{item['mood']} • {item['language']} • {item['ott']} • {item['runtime']} min")
            if c3.button("Watched / Remove", key=f"rem_{idx}"):
                remove_from_watchlist(item["title"])
                st.rerun()

# --- Tab 3: Add Custom Title ---
with tab_add:
    with st.form("add_title_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        title = c1.text_input("Title", placeholder="e.g. Leo")
        t_type = c2.selectbox("Format", ["Movie", "Series"])
        c3, c4, c5 = st.columns(3)
        mood = c3.selectbox("Mood", ["Feel-Good", "Thriller", "Action", "Comedy", "Mind-Bending", "Drama"])
        language = c4.text_input("Language", value="Tamil")
        ott = c5.text_input("OTT Platform", value="Netflix")
        c6, c7 = st.columns(2)
        runtime = c6.number_input("Runtime (mins)", min_value=10, max_value=300, value=140)
        rating = c7.number_input("Rating (out of 10)", min_value=1.0, max_value=10.0, value=8.0, step=0.1)

        if st.form_submit_button("Add to Catalogue", type="primary"):
            if title.strip():
                new_item = {
                    "title": title.strip(),
                    "type": t_type,
                    "mood": mood,
                    "runtime": int(runtime),
                    "language": language.strip(),
                    "ott": ott.strip(),
                    "rating": float(rating),
                }
                st.session_state.catalogue.append(new_item)
                save_json(CATALOGUE_FILE, st.session_state.catalogue)
                st.success(f"Added '{title.strip()}' to your local catalogue!")
                st.rerun()
            else:
                st.error("Please enter a title.")