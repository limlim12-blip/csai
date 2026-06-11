import osmnx as ox
import pydeck as pdk
import streamlit as st
import time
import numpy as np


def my_geom_coord_extractor(input_geom):
    if (input_geom is None) or (input_geom is np.nan):
        return []
    else:
        if input_geom.geom_type[: len("multi")].lower() == "multi":
            full_coord_list = []
            for geom_part in input_geom.geoms:
                geom_part_2d_coords = [
                    [coord[0], coord[1]] for coord in list(geom_part.coords)
                ]
                full_coord_list.append(geom_part_2d_coords)
        else:
            full_coord_list = [
                [coord[0], coord[1]] for coord in list(input_geom.coords)
            ]
        return full_coord_list


@st.cache_data
def load_prepared_graph():
    try:
        filepath = "/home/lim/data/Projects/csai/data/Badinh.graphml"
        G = ox.load_graphml(filepath)
    except Exception:
        G = ox.graph_from_place("Ba Dinh Ward, Hanoi, Vietnam", network_type="drive")

    nodes_df, edges_df = ox.graph_to_gdfs(G)
    edges_df["coord_list"] = edges_df["geometry"].apply(my_geom_coord_extractor)

    return G, nodes_df, edges_df


G, nodes, edges = load_prepared_graph()
start_node = list(G.nodes())[0]
view_state = pdk.ViewState(
    latitude=nodes["y"].mean(), longitude=nodes["x"].mean(), zoom=14
)


if st.button("start"):
    all_edges = list(edges.index)
    active_paths = []
    step = 0
    map_placeholder = st.empty()

    while step < len(all_edges):
        u, v, key = all_edges[step]
        step += 1
        path_coords = edges.loc[(u, v, key), "coord_list"]
        if len(path_coords) > 0:
            active_paths.append({"path": path_coords, "tool_tip": step})

        path_layer = pdk.Layer(
            "PathLayer",
            data=active_paths,
            auto_highlight=True,
            pickable=True,
            get_path="path",
            get_width=5,
            get_color=[0, 150, 255, 255],
            width_min_pixels=3,
        )

        r = pdk.Deck(
            layers=path_layer,
            initial_view_state=view_state,
            tooltip={
                "html": "<b>Elevation Value:</b> {tool_tip}",
                "style": {"color": "white"},
            },
        )

        map_placeholder.pydeck_chart(r)
        time.sleep(0.01)
