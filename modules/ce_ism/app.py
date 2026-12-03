from pathlib import Path
import pandas as pd
from shiny import App, Inputs, Outputs, Session, reactive, render, ui, module
from shinywidgets import output_widget, render_plotly
import plotly.graph_objects as go
from glob import glob
from types import SimpleNamespace

app_dir = Path(__file__).parent

# ========= UI =========
@module.ui
def ce_ism_ui():
    return ui.page_sidebar(
        # Sidebar layout with input controls
        ui.sidebar(
            ui.h4("🔬 GRACE ISM Plots", style="color: #003594; margin-bottom: 1rem;"),
            ui.output_ui("cell_options_ui"),
            ui.output_ui("motif_options_ui"),
            ui.hr(),
            ui.div(
                ui.p(
                    "💡 Select a cell type and motif to visualize ISM plots.",
                    style="font-size: 0.90em; color: #A23B72; font-style: italic;"
                )
            ),
            width=300,
        ),
        # Main layout
        ui.layout_column_wrap(
            ui.card(
                # ui.card_header(
                #     ui.div(
                #         "📈 Contribution Scores Plot",
                #         style="font-size: 1.2em; font-weight: 600;"
                #     )
                # ),
                ui.output_ui("plot_motif_activity_in_cell_type"),
                fill=True,
                # full_screen=True,
            ),
            width=1,
        ),
        # title=ui.div(
        #     ui.h2(
        #         "CE motif contribution plots ",
        #         style="color: #770538; font-weight: 600; margin: 0;"
        #     ),
        #     style="width: 100%; display: flex; justify-content: center; align-items: center;"
        # ),
        fillable=True,
    )


# ========= SERVER =========
@module.server
def ce_ism_server(input: Inputs, output: Outputs, session: Session):

    @output
    @render.ui
    def cell_options_ui():
        try:
            data_dir = Path(app_dir) / "data"
            if not data_dir.exists():
                return ui.div(
                    ui.tags.i(class_="fas fa-exclamation-triangle", style="color: #ff6b6b;"),
                    " No data directory found.",
                    style="padding: 1rem; background-color: #ffebee; border-radius: 8px; color: #c62828;"
                )
            
            # list subdirectories under data as cell types
            cell_dirs = [
                SimpleNamespace(name=p.name.split("_", 1)[0])
                for p in data_dir.iterdir()
                if p.is_dir()
            ]
            cell_list = sorted([p.name for p in cell_dirs])
            
            if not cell_list:
                return ui.div(
                    ui.tags.i(class_="fas fa-folder-open", style="color: #ff9800;"),
                    "No cell type directories found.",
                    style="padding: 1rem; background-color: #fff3e0; border-radius: 8px; color: #e65100;"
                )
            
            return ui.div(
                ui.input_selectize(
                    "ct", 
                    ui.div(
                        ui.tags.i(class_="fas fa-flask", style="margin-right: 0.5rem;"),
                        "Cell Type",
                        style="font-weight: 600;"
                    ),
                    choices=cell_list, 
                    selected=cell_list[0],
                    width="100%"
                ),
                ui.div(
                    f"📁 {len(cell_list)} cell type(s) available",
                    style="font-size: 0.85em; color: #666; margin-top: 0.5rem;"
                )
            )
        except Exception as e:
            return ui.div(
                f"❌ Error loading cell types: {str(e)}",
                style="padding: 1rem; background-color: #ffebee; border-radius: 8px; color: #c62828;"
            )

    @output
    @render.ui
    def motif_options_ui():
        try:
            selected_ct = input.ct()
            if not selected_ct:
                return ui.div(
                    "⏳ Waiting for cell type selection...",
                    style="padding: 1rem; background-color: #e3f2fd; border-radius: 8px; color: #1565c0;"
                )

            cell_dir = Path(app_dir) / "data" / f"{selected_ct}"
            if not cell_dir.exists():
                return ui.div(
                    f"❌ Cell type directory not found: {selected_ct}",
                    style="padding: 1rem; background-color: #ffebee; border-radius: 8px; color: #c62828;"
                )

            # find *.activity.html files for that cell type
            html_files = list(cell_dir.glob(f"*.html"))
            motif_list = [f.name.removeprefix(f"tomtom.{selected_ct}.").removesuffix(".html") for f in html_files]

            if not motif_list:
                return ui.div(
                    ui.tags.i(class_="fas fa-dna", style="color: #ff9800; margin-right: 0.5rem;"),
                    f"No motif files found for {selected_ct}",
                    style="padding: 1rem; background-color: #fff3e0; border-radius: 8px; color: #e65100;"
                )
            
            return ui.div(
                ui.input_selectize(
                    "motif", 
                    ui.div(
                        ui.tags.i(class_="fas fa-dna", style="margin-right: 0.5rem;"),
                        "CEs",
                        style="font-weight: 600;"
                    ),
                    choices=sorted(motif_list), 
                    selected=motif_list[0],
                    width="100%"
                ),
                ui.div(
                    f"🧬 {len(motif_list)} Composite Element configuration(s) available for {selected_ct}",
                    style="font-size: 0.85em; color: #666; margin-top: 0.5rem;"
                )
            )
        except Exception as e:
            return ui.div(
                f"❌ Error loading motifs: {str(e)}",
                style="padding: 1rem; background-color: #ffebee; border-radius: 8px; color: #c62828;"
            )
    

    @output
    @render.ui
    def plot_motif_activity_in_cell_type():
        try:
            selected_ct = input.ct()
            selected_motif = input.motif()
            
            if not selected_ct:
                return ui.div(
                    ui.div(
                        ui.tags.i(class_="fas fa-arrow-left", style="font-size: 3rem; color: #90caf9; margin-bottom: 1rem;"),
                        style="text-align: center;"
                    ),
                    ui.h4("Select a Cell Type", style="color: #1565c0; text-align: center;"),
                    ui.p(
                        "Choose a cell type from the sidebar to begin.",
                        style="text-align: center; color: #666;"
                    ),
                    style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #e3f2fd; border-radius: 12px; padding: 2rem;"
                )
            
            if not selected_motif:
                return ui.div(
                    ui.div(
                        ui.tags.i(class_="fas fa-dna", style="font-size: 3rem; color: #ce93d8; margin-bottom: 1rem;"),
                        style="text-align: center;"
                    ),
                    ui.h4("Select a Motif", style="color: #7b1fa2; text-align: center;"),
                    ui.p(
                        f"Cell type '{selected_ct}' selected. Now choose a motif.",
                        style="text-align: center; color: #666;"
                    ),
                    style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #f3e5f5; border-radius: 12px; padding: 2rem;"
                )
            
            svg_path = f"ce_ism/{selected_ct}/tomtom.{selected_ct}.{selected_motif}.html"

            if svg_path:
                return ui.div(
                    # Info banner
                    ui.div(
                        ui.div(
                            ui.tags.strong("Cell Type: ", style="color: #003594;"),
                            selected_ct,
                            style="margin-right: 2rem;"
                        ),
                        ui.div(
                            ui.tags.strong("CE: ", style="color: #A23B72;"),
                            selected_motif,
                        ),
                        style="display: flex; justify-content: center; align-items: center; padding: 1rem; background-color: #f8f8fb; border-radius: 8px; margin-bottom: 1rem; flex-wrap: wrap; gap: 1rem;"
                    ),
                    ui.br(),
                    # Button container (FIXED)
                    ui.div(
                        ui.tags.a(
                            ui.tags.button(
                                ui.div("📊 Click to Open TomTom Visualization for CE"),
                                ui.div(f"{selected_motif} in {selected_ct}"),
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
                                    """,
                            ),
                            href=svg_path,
                            target="_blank",
                            style="text-decoration: none; display: inline-block; background: transparent !important;"
                        ),
                        style="""
                            text-align: center;
                            background: transparent !important;
                        """
                    )
                )
            else:
                return ui.div(
                    ui.div(
                        ui.tags.i(class_="fas fa-file-excel", style="font-size: 3rem; color: #e57373; margin-bottom: 1rem;"),
                        style="text-align: center;"
                    ),
                    ui.h4("Activity Plot Not Found", style="color: #c62828; text-align: center;"),
                    ui.p(
                        f"File expected: {svg_path.name}",
                        style="text-align: center; color: #666; font-family: monospace; font-size: 0.9em;"
                    ),
                    ui.p(
                        "Please check if the file exists in the data directory.",
                        style="text-align: center; color: #666;"
                    ),
                    style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #ffebee; border-radius: 12px; padding: 2rem;"
                )
        except Exception as e:
            return ui.div(
                ui.div(
                    ui.tags.i(class_="fas fa-exclamation-circle", style="font-size: 3rem; color: #e57373; margin-bottom: 1rem;"),
                    style="text-align: center;"
                ),
                ui.h4("Error Loading Plot", style="color: #c62828; text-align: center;"),
                ui.p(
                    str(e),
                    style="text-align: center; color: #666; font-family: monospace; background-color: #fff; padding: 1rem; border-radius: 4px; max-width: 600px;"
                ),
                style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #ffebee; border-radius: 12px; padding: 2rem;"
            )