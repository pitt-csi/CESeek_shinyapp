from pathlib import Path
import pandas as pd
from shiny import App, Inputs, Outputs, Session, reactive, render, ui, module
from shinywidgets import output_widget, render_plotly
import plotly.graph_objects as go
from glob import glob
import numpy as np
import pyarrow.parquet as pq
import plotly.colors as pc

app_dir = Path(__file__).parent

# ========= UI =========
@module.ui
def cap_match_ui():
    return ui.div(
        # Main header
        # ui.h2(
        #     "Matching CEseek Functional Motifs to CAP-SELEX CE Motifs", 
        #     style="""
        #         color: #770538; 
        #         font-weight: 600; 
        #         text-align: center; 
        #         margin-bottom: 40px; 
        #         background: transparent !important;
        #         text-shadow: 0 2px 4px rgba(119, 5, 56, 0.1);
        #         letter-spacing: 0.5px;
        #     """,
        # ),

        # ===== SECTION 1: Clustering Visualization =====
        ui.card(
            ui.panel_well(
                ui.output_ui("dynamic_chip_ui"),
                style="""
                    background: transparent !important; 
                    padding: 40px 20px; 
                    box-shadow: none !important; 
                    border: none !important;
                    margin: 0;
                """,
            ),
            style="""
                background: transparent !important; 
                box-shadow: none !important; 
                border: none !important; 
                padding: 0;
                margin: 0;
            """,
        ),
    )

# ========= SERVER =========
@module.server
def cap_match_server(input: Inputs, output: Outputs, session: Session):
    html_filename = "cap_match/tomtom.functional_CEs_to_CAP_SELEX_all_set_thresh_0001.html"

    @output
    @render.ui
    def dynamic_chip_ui():
        return ui.div(
            ui.tags.a(
                ui.tags.button(
                    "📊 Click to Open TomTom Visualization",
                    style="""
                        background: linear-gradient(135deg, #770538, #5a0428);
                        color: white;
                        padding: 20px 40px;
                        font-size: 18px;
                        font-weight: 600;
                        border: none;
                        border-radius: 16px;
                        cursor: pointer;
                        box-shadow: 
                            0 12px 24px rgba(119, 5, 56, 0.3),
                            0 4px 8px rgba(0,0,0,0.1);
                        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
                        font-family: inherit;
                        letter-spacing: 0.5px;
                        position: relative;
                        overflow: hidden;
                        text-transform: uppercase;
                        text-decoration: none;
                    """,
                    onmouseover="""
                        this.style.background = 'linear-gradient(135deg, #5a0428, #3d0220)';
                        this.style.boxShadow = '0 20px 40px rgba(119, 5, 56, 0.4), 0 8px 16px rgba(0,0,0,0.2)';
                        this.style.transform = 'translateY(-4px) scale(1.02)';
                    """,
                    onmouseout="""
                        this.style.background = 'linear-gradient(135deg, #770538, #5a0428)';
                        this.style.boxShadow = '0 12px 24px rgba(119, 5, 56, 0.3), 0 4px 8px rgba(0,0,0,0.1)';
                        this.style.transform = 'translateY(0) scale(1)';
                    """
                ),
                href=html_filename,
                target="_blank",
                style="text-decoration: none; display: inline-block; background: transparent !important;"
            ),
            style="""
                text-align: center; 
                padding: 80px 30px; 
                background: transparent !important;
            """
        )
