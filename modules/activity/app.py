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
def activity_ui():
    return ui.page_sidebar(
        # Sidebar layout with input controls
        ui.sidebar(
            ui.h4("🔬 CE Configuration Plots", style="color: #003594; margin-bottom: 1rem;"),
            ui.output_ui("cell_options_ui"),
            ui.output_ui("motif_options_ui"),
            ui.hr(),
            ui.div(
                ui.p(
                    "💡 Select a cell type and motif pair to visualize configuration plots.",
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
                full_screen=True,
            ),
            width=1,
            style="background-color: transparent;"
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
def activity_server(input: Inputs, output: Outputs, session: Session):

    def motif_to_display(motif_list):
        motif2display_dict = {}
        used = set()
        for motif in motif_list:
            # # A.B or A.B:C  -> A::B
            # if "." in motif and (":" not in motif or motif.index(".") < motif.index(":")):
            #     a, rest = motif.split(".", 1)
            #     b = rest.split(":")[0]
            #     display =  f"{a}::{b}"

            # # A:B.C or A:B.C:D -> A::C
            # elif ":" in motif and "." in motif:
            #     a = motif.split(":")[0]
            #     c = motif.split(".")[1].split(":")[0]
            #     display = f"{a}::{c}"
            # else:
            #     display = motif
            # simple replacement
            display = motif.replace(".", "::")
            
            # enforce uniqueness
            if display in used:
                display = motif

            motif2display_dict[motif] = display
            used.add(display)

        # Reverse the dictionary to ensure display names are unique keys
        global display2motif_dict
        display2motif_dict = {v: k for k, v in motif2display_dict.items()}
        return motif2display_dict, display2motif_dict
    
    @output
    @render.ui
    def cell_options_ui():
        try:
            data_dir = Path(app_dir) / "data"
            if not data_dir.exists():
                return ui.div(
                    ui.tags.i(class_="fas fa-exclamation-triangle", style="color: #ff6b6b;"),
                    "No data directory found.",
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
            
            # find *.activity.svg files for that cell type
            svg_files = list(cell_dir.glob(f"*.svg"))
            motif_list = [f.name.removeprefix("heatmap.CE_configuration_activity_from_bigwig.").removesuffix(".svg") for f in svg_files]
            display_dict, _ = motif_to_display(motif_list)
            display_list = sorted(display_dict.values())

            if not display_list:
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
                        "Motif Pair",
                        style="font-weight: 600;"
                    ),
                    choices=display_list, 
                    selected=display_list[0],
                    width="100%"
                ),
                ui.div(
                    f"🧬 {len(display_list)} motif pairs available for {selected_ct}",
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
            selected_motif =  display2motif_dict[input.motif()] #input.motif()

            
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
                    ui.h4("Select a Motif Pair", style="color: #7b1fa2; text-align: center;"),
                    ui.p(
                        f"Cell type '{selected_ct}' selected. Now choose a motif pair.",
                        style="text-align: center; color: #666;"
                    ),
                    style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #f3e5f5; border-radius: 12px; padding: 2rem;"
                )

            svg_path = Path(app_dir) / "data" / f"{selected_ct}" / f"heatmap.CE_configuration_activity_from_bigwig.{selected_motif}.svg"

            if svg_path.exists():
                svg_content = svg_path.read_text()
                return ui.div(
                    # Info banner
                    ui.div(
                        ui.div(
                            ui.tags.strong("Cell Type: ", style="color: #003594;"),
                            selected_ct,
                            style="margin-right: 2rem;"
                        ),
                        ui.div(
                            ui.tags.strong("Motif Pair: ", style="color: #A23B72;"),
                            input.motif(),
                        ),
                        style="display: flex; justify-content: center; align-items: center; padding: 1rem; background-color: #f8f8fb; border-radius: 8px; margin-bottom: 1rem; flex-wrap: wrap; gap: 1rem;"
                    ),
                    # SVG content
                    ui.div(
                        ui.HTML(svg_content),
                        style="""
                            display: flex;
                            justify-content: center;
                            align-items: center;
                            padding: 0;
                            margin: 0;
                        """,
                        class_="svg-container"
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