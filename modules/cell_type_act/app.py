from pathlib import Path
import base64

import pandas as pd
from shiny import Inputs, Outputs, Session, render, ui, module

app_dir = Path(__file__).parent


# ========= UI =========
@module.ui
def cell_type_act_ui():
    return ui.page_sidebar(
        ui.sidebar(
            ui.h4("🔬 Cell Type Activity Plots", style="color: #003594; margin-bottom: 1rem;"),
            ui.output_ui("motif_options_ui"),
            ui.hr(),
            ui.div(
                ui.p(
                    "💡 Select a CE to visualize cell type activity.",
                    style="font-size: 0.90em; color: #A23B72; font-style: italic;",
                )
            ),
            width=300,
        ),
        ui.layout_column_wrap(
            ui.card(

                ui.output_ui("plot_motif_activity_in_cell_type"),
                fill=True,
                full_screen=True,
            ),
            width=1,
        ),
        # title=ui.div(
        #     ui.h2(
        #         "CE motif cell type specific activity",
        #         style="color: #770538; font-weight: 600; margin: 0;"
        #     ),
        #     style="width: 100%; display: flex; justify-content: center; align-items: center;"
        # ),
        fillable=True,
    )


# ========= SERVER =========
@module.server
def cell_type_act_server(input: Inputs, output: Outputs, session: Session):

    @output
    @render.ui
    def motif_options_ui():
        try:
            data_dir = app_dir / "data"

            if not data_dir.exists():
                return ui.div(
                    ui.tags.i(
                        class_="fas fa-exclamation-triangle",
                        style="color: #ff6b6b; margin-right: 0.5rem;",
                    ),
                    "No data directory found.",
                    style=(
                        "padding: 1rem; background-color: #ffebee; border-radius: 8px; "
                        "color: #c62828;"
                    ),
                )

            # Find *.pdf files
            pdf_files = list(data_dir.glob("*.pdf"))

            # Extract motif names as "middle" part of filename
            middle_elements = [f.name.split(".")[1:-1] for f in pdf_files]
            motif_list = [".".join(parts) for parts in middle_elements if parts]

            if not motif_list:
                return ui.div(
                    ui.tags.i(
                        class_="fas fa-dna",
                        style="color: #ff9800; margin-right: 0.5rem;",
                    ),
                    "No motif files found",
                    style=(
                        "padding: 1rem; background-color: #fff3e0; border-radius: 8px; "
                        "color: #e65100;"
                    ),
                )

            motif_list = sorted(set(motif_list))

            return ui.div(
                ui.input_selectize(
                    "motif",
                    ui.div(
                        ui.tags.i(
                            class_="fas fa-dna", style="margin-right: 0.5rem;"
                        ),
                        "CEs",
                        style="font-weight: 600;",
                    ),
                    choices=motif_list,
                    selected=motif_list[0],
                    width="100%",
                ),
                ui.div(
                    f"🧬 {len(motif_list)} Composite Element configuration(s) available",
                    style=(
                        "font-size: 0.85em; color: #666; margin-top: 0.5rem;"
                    ),
                ),
            )
        except Exception as e:
            return ui.div(
                f"❌ Error loading motifs: {str(e)}",
                style=(
                    "padding: 1rem; background-color: #ffebee; border-radius: 8px; "
                    "color: #c62828;"
                ),
            )

    @output
    @render.ui
    def plot_motif_activity_in_cell_type():
        try:
            selected_motif = input.motif()

            if not selected_motif:
                return ui.div(
                    ui.div(
                        ui.tags.i(
                            class_="fas fa-dna",
                            style=(
                                "font-size: 3rem; color: #ce93d8; margin-bottom: 1rem;"
                            ),
                        ),
                        style="text-align: center;",
                    ),
                    ui.h4(
                        "Select a Motif",
                        style="color: #7b1fa2; text-align: center;",
                    ),
                    ui.p(
                        "Choose a motif from the sidebar to see its activity plot.",
                        style="text-align: center; color: #666;",
                    ),
                    style=(
                        "display: flex; flex-direction: column; justify-content: center; "
                        "align-items: center; height: 400px; background-color: #f3e5f5; "
                        "border-radius: 12px; padding: 2rem;"
                    ),
                )

            data_dir = app_dir / "data"

            # Find any file whose name ends with "<selected_motif>.pdf"
            candidates = list(data_dir.glob("*.pdf"))
            matches = [
                p for p in candidates if p.name.endswith(f"{selected_motif}.pdf")
            ]

            if matches:
                pdf_path = matches[0]
            else:
                # Fallback: exact "<motif>.pdf"
                pdf_path = data_dir / f"{selected_motif}.pdf"

            if pdf_path.exists():
                pdf_bytes = pdf_path.read_bytes()
                b64 = base64.b64encode(pdf_bytes).decode("ascii")
                pdf_src = f"data:application/pdf;base64,{b64}"

                return ui.div(
                    # Info banner
                    ui.div(
                        ui.div(
                            ui.tags.strong(
                                "CE: ", style="color: #A23B72;"
                            ),
                            selected_motif,
                        ),
                        style=(
                            "display: flex; justify-content: center; align-items: center; "
                            "padding: 1rem; background-color: #f8f8fb; border-radius: 8px; "
                            "margin-bottom: 1rem; flex-wrap: wrap; gap: 1rem;"
                        ),
                    ),
                    # PDF embed with download link
                    ui.div(
                        ui.tags.object(
                            data=pdf_src,
                            type="application/pdf",
                            width="100%",
                            height="700px",
                        ),
                        ui.div(
                            ui.a(
                                "Download PDF",
                                href=pdf_src,
                                download=pdf_path.name,
                                style="margin-top:0.5rem;",
                            ),
                            style="text-align:center; margin-top:0.5rem;",
                        ),
                        style=(
                            "display: flex; justify-content: center; align-items: center; "
                            "min-height: 400px;"
                        ),
                    ),
                )
            else:
                return ui.div(
                    ui.div(
                        ui.tags.i(
                            class_="fas fa-file-excel",
                            style=(
                                "font-size: 3rem; color: #e57373; margin-bottom: 1rem;"
                            ),
                        ),
                        style="text-align: center;",
                    ),
                    ui.h4(
                        "Activity Plot Not Found",
                        style="color: #c62828; text-align: center;",
                    ),
                    ui.p(
                        f"File expected to end with: {selected_motif}.pdf",
                        style=(
                            "text-align: center; color: #666; font-family: monospace; "
                            "font-size: 0.9em;"
                        ),
                    ),
                    ui.p(
                        "Please check if the file exists in the data directory.",
                        style="text-align: center; color: #666;",
                    ),
                    style=(
                        "display: flex; flex-direction: column; justify-content: center; "
                        "align-items: center; height: 400px; background-color: #ffebee; "
                        "border-radius: 12px; padding: 2rem;"
                    ),
                )
        except Exception as e:
            return ui.div(
                ui.div(
                    ui.tags.i(
                        class_="fas fa-exclamation-circle",
                        style=(
                            "font-size: 3rem; color: #e57373; margin-bottom: 1rem;"
                        ),
                    ),
                    style="text-align: center;",
                ),
                ui.h4(
                    "Error Loading Plot",
                    style="color: #c62828; text-align: center;",
                ),
                ui.p(
                    str(e),
                    style=(
                        "text-align: center; color: #666; font-family: monospace; "
                        "background-color: #fff; padding: 1rem; border-radius: 4px; "
                        "max-width: 600px;"
                    ),
                ),
                style=(
                    "display: flex; flex-direction: column; justify-content: center; "
                    "align-items: center; height: 400px; background-color: #ffebee; "
                    "border-radius: 12px; padding: 2rem;"
                ),
            )
