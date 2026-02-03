from pathlib import Path
import pandas as pd
from shiny import Inputs, Outputs, Session, render, ui, module
from shiny import render as shiny_render

app_dir = Path(__file__).parent


# ========= UI =========
@module.ui
def transcompel_ui():
    return ui.card(
        ui.card_header(
            ui.h2(
                "Matching CEseek Functional Motifs to TransCompel Motifs",
                style=(
                    "color: #770538; font-weight: 600; text-align: center; "
                    "margin-bottom: 0;"
                ),
            )
        ),
        ui.card_body(
            ui.h3(
                "TransCompel Matches Table",
                style="text-align: center; margin-bottom: 10px;",
            ),
            ui.output_data_frame("trancompel_table"),
        ),
        full_screen=True,
        fill=True,          # allow card to grow/shrink
        height="70vh",      # normal view height; full-screen will override
    )


# ========= SERVER =========
@module.server
def transcompel_server(input: Inputs, output: Outputs, session: Session):

    @render.data_frame
    def trancompel_table():
        df = pd.read_csv(app_dir / "data" / "Transcompel_CEs.csv")
        df = df.replace(r"^\s*$", pd.NA, regex=True).dropna(how="all")
        # Let the table use all available width/height inside the card
        return shiny_render.DataTable(
            df,
            filters=True,
            width="100%",      # important: use full card width
            height="100%",     # takes card body height
        )
