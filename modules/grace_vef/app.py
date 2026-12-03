from pathlib import Path
import pandas as pd
from shiny import App, Inputs, Outputs, Session, reactive, render, ui, module
from shinywidgets import output_widget, render_plotly
import plotly.graph_objects as go
from glob import glob

app_dir = Path(__file__).parent

# ========= UI =========
@module.ui
def grace_vef_ui():
    return ui.page_sidebar(
        # Sidebar layout with input controls
        ui.sidebar(
            ui.h4("🔬 Variant Impact Plots", style="color: #003594; margin-bottom: 1rem;"),
            ui.output_ui("variant_source_ui"),
            ui.output_ui("variant_options_ui"),
            ui.hr(),
            ui.div(
                ui.p(
                    "💡 Select a variant to visualize its effect prediction.",
                    style="font-size: 0.90em; color: #555; font-style: italic;"
                ),
                ui.p(
                    "🧬 The variant is centered at: position 24 for curated and position 25 for validated",
                    style="font-size: 0.85em; color: #A23B72;"
                )
            ),
            width=300,
        ),
        # Main layout
        ui.layout_column_wrap(
            ui.card(
                # ui.card_header(
                #     ui.div(
                #         "📈 Variant Effect Prediction",
                #         style="font-size: 1.2em; font-weight: 600;"
                #     )
                # ),
                ui.output_ui("plot_variant_activity"),
                fill=True,
                full_screen=True,
            ),
            width=1,
        ),
        # title=ui.div(
        #     ui.h2(
        #         "GRACE Variant Effect Prediction",
        #         style="color: #770538; font-weight: 600; margin: 0;"
        #     ),
        #     style="width: 100%; display: flex; justify-content: center; align-items: center;"
        # ),
        fillable=True,
    )


# ========= SERVER =========
@module.server
def grace_vef_server(input: Inputs, output: Outputs, session: Session):
    
    @output
    @render.ui
    def variant_source_ui():
        # radio selection for source (curated / validated)
        variant_source_choices = ["Curated", "Validated"]
        variant_source_default = variant_source_choices[0]

        # UI element (can be included in the returned UI)
        return ui.input_radio_buttons(
            "variant_source",
            ui.div(
                ui.tags.i(class_="fas fa-filter", style="margin-right: 0.5rem;"),
                "Source",
                style="font-weight: 600;"
            ),
            choices=variant_source_choices,
            selected=variant_source_default,
            inline=True,
            width="100%"
        )


    @output
    @render.ui
    def variant_options_ui():
        try:
            data_dir = Path(app_dir) / "data" / input.variant_source()
            
            if not data_dir.exists():
                return ui.div(
                    ui.tags.i(class_="fas fa-exclamation-triangle", style="color: #ff6b6b;"),
                    "No data directory found.",
                    style="padding: 1rem; background-color: #ffebee; border-radius: 8px; color: #c62828;"
                )

            # find *.GRACE.svg files
            svg_files = list(data_dir.glob("*.GRACE.svg"))
            variant_list = [f.name.removesuffix(".GRACE.svg") for f in svg_files]

            if not variant_list:
                return ui.div(
                    ui.tags.i(class_="fas fa-dna", style="color: #ff9800; margin-right: 0.5rem;"),
                    "No variant files found",
                    style="padding: 1rem; background-color: #fff3e0; border-radius: 8px; color: #e65100;"
                )
            
            return ui.div(
                ui.input_selectize(
                    "variant", 
                    ui.div(
                        ui.tags.i(class_="fas fa-dna", style="margin-right: 0.5rem;"),
                        "Variant",
                        style="font-weight: 600;"
                    ),
                    choices=sorted(variant_list), 
                    selected=variant_list[0],
                    width="100%"
                ),
                ui.div(
                    f"🧬 {len(variant_list)} variant(s) available",
                    style="font-size: 0.85em; color: #666; margin-top: 0.5rem;"
                )
            )
        except Exception as e:
            return ui.div(
                f"❌ Error loading variant predictions: {str(e)}",
                style="padding: 1rem; background-color: #ffebee; border-radius: 8px; color: #c62828;"
            )
    
    @output
    @render.ui
    def plot_variant_activity():
        try:
            selected_variant = input.variant()

            if not selected_variant:
                return ui.div(
                    ui.div(
                        ui.tags.i(class_="fas fa-dna", style="font-size: 3rem; color: #ce93d8; margin-bottom: 1rem;"),
                        style="text-align: center;"
                    ),
                    ui.h4("Select a Variant", style="color: #7b1fa2; text-align: center;"),
                    ui.p(
                        "Choose a variant from the sidebar to see its effect prediction.",
                        style="text-align: center; color: #666;"
                    ),
                    style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #f3e5f5; border-radius: 12px; padding: 2rem;"
                )

            svg_path = Path(app_dir) / "data" / input.variant_source()/ f"{selected_variant}.GRACE.svg"
            disease_map_path = Path(app_dir) / "data" / "variant_disease_map.tsv"
            disease_map = pd.read_csv(disease_map_path, sep="\t", header=0)
            if input.variant_source() == "Curated":
                try:
                    associated_disease = disease_map.loc[disease_map["rsid"] == selected_variant, "diseases"].values[0]
                except:
                    associated_disease = "Unknown"
            else:
                try:
                    variant_id = selected_variant.split(":")[0]  # Extract rsID from the filename
                    associated_disease = disease_map.loc[disease_map["rsid"] == variant_id, "diseases"].values[0]
                except:
                    associated_disease = "Unknown"

            if svg_path.exists():
                svg_content = svg_path.read_text()
                return ui.div(
                    # Info banner
                    ui.div(
                        ui.div(
                            ui.tags.strong("Variant ID: ", style="color: #A23B72;"),
                            selected_variant,
                        ),
                        ui.div(
                            ui.tags.strong("Associated Disease: ", style="color: #A23B72;"),
                            associated_disease
                        ),
                        ui.div(
                            ui.tags.span("📊 ", style="margin-right: 0.5rem;"),
                            "GRACE Prediction",
                            style="color: #003594; font-weight: 500;"
                        ),
                        style="display: flex; justify-content: center; align-items: center; padding: 1rem; background-color: #f8f8fb; border-radius: 8px; margin-bottom: 1rem; flex-wrap: wrap; gap: 2rem;"
                    ),
                    # SVG content
                    ui.div(
                        ui.HTML(svg_content),
                        style="display: flex; justify-content: center; align-items: center; min-height: 400px; padding: 1rem;"
                    ),
                    # Help text
                    ui.div(
                        ui.p(
                            "💡 Tip: Use the full-screen button (↗) for better visibility",
                            style="text-align: center; color: #666; font-size: 0.9em; font-style: italic; margin-top: 1rem;"
                        )
                    )
                )
            else:
                return ui.div(
                    ui.div(
                        ui.tags.i(class_="fas fa-file-excel", style="font-size: 3rem; color: #e57373; margin-bottom: 1rem;"),
                        style="text-align: center;"
                    ),
                    ui.h4("Prediction Plot Not Found", style="color: #c62828; text-align: center;"),
                    ui.p(
                        f"Expected file: {svg_path.name}",
                        style="text-align: center; color: #666; font-family: monospace; font-size: 0.9em; background-color: #fff; padding: 0.5rem 1rem; border-radius: 4px; display: inline-block;"
                    ),
                    ui.p(
                        "Please check if the file exists in the data directory.",
                        style="text-align: center; color: #666; margin-top: 1rem;"
                    ),
                    style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #ffebee; border-radius: 12px; padding: 2rem;"
                )
        except Exception as e:
            import traceback
            return ui.div(
                ui.div(
                    ui.tags.i(class_="fas fa-exclamation-circle", style="font-size: 3rem; color: #e57373; margin-bottom: 1rem;"),
                    style="text-align: center;"
                ),
                ui.h4("Error Loading Plot", style="color: #c62828; text-align: center;"),
                ui.div(
                    ui.p("Error details:", style="font-weight: 600; margin-bottom: 0.5rem;"),
                    ui.pre(
                        str(e),
                        style="text-align: left; color: #666; font-family: monospace; background-color: #fff; padding: 1rem; border-radius: 4px; overflow-x: auto; font-size: 0.85em;"
                    ),
                ),
                style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 400px; background-color: #ffebee; border-radius: 12px; padding: 2rem; max-width: 800px; margin: 0 auto;"
            )