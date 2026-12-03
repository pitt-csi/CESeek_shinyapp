# Composite Element Portal

The **CE Portal** is an interactive [Shiny for Python](https://shiny.posit.co/py/) application for exploring Composite Element (CE) motifs predicted by CEseek, developed by the **Center for Systems Immunology (CSI)** at the University of Pittsburgh.

**Live application:** https://pitt-csi.shinyapps.io/ceportal/
**Manuscript:** [Nature (2026)](https://www.nature.com/articles/s41586-026-11356-z)

---

## Overview

The portal provides an interface to browse and visualize:

| Module | Folder | Content |
|---|---|---|
| Candidate CEs | `modules/clustering` | D3 motif-clustering tree of candidate CEs (ImmGen OCRs) |
| Functional cCEs | `modules/mpra` | MPRA activity plots for wild-type and mutant cCEs |
| CEs x CAP-SELEX | `modules/cap_match`, `modules/cap_selex` | TomTom matches / clustering against CAP-SELEX motifs |
| CEs x CistromeDB | `modules/cistrome_match` | TomTom matches against CistromeDB *de novo* motifs |
| CEs x JASPAR | `modules/clus_jas` | Clustering of CEseek simple motifs with JASPAR 2024 |
| CE contribution plots | `modules/contribution` | PWM / CWM contribution plots per cell type |
| CE configuration activity | `modules/activity` | Activity heatmaps by CE configuration |
| CE ISM | `modules/ce_ism` | TomTom reports for GRACE ISM-derived PWMs vs CEseek PWMs |
| Cell-type activity | `modules/cell_type_act` | AlphaGenome-based CE activity plots |
| Variant effects | `modules/grace_vef` | GRACE variant-effect plots (validated and curated variants) |

---

## Repository contents

This repository contains the **application code** and a small **template dataset** (about three example files per data folder) so the app starts and each module's expected input layout is visible. The full dataset is not tracked in git; it is what powers the live app.

### Data layout

Each module reads files from its own `data/` or `www/` folder:

```
modules/
├── activity/data/<CellType>/heatmap.CE_configuration_activity_from_bigwig.<CE>.svg
├── ce_ism/data/<CellType>/tomtom.<CellType>.<CE>.html
├── cell_type_act/data/motif_activity_alphagenome_bw_like.<CE>.pdf
├── contribution/data/<CellType>_filtered/PWM_CWM.<CE>.svg
├── grace_vef/data/{Validated,Curated}/<variant>.GRACE.svg
├── grace_vef/data/variant_disease_map.tsv
├── mpra/data/<CellType>/<CE>.<CellType>.activity.svg
├── clustering/www/CE_CEseek_D3_dynamic_tree.html (+ CE_CEseek_aligned_logos/, js/)
├── cap_selex/www/CAP_SELEX_motif_analysis_D3_dynamic_tree.html (+ *_aligned_logos/, js/)
├── clus_jas/www/JASPAR2024_CORE_vertebrates_CEseek.simple_motif_D3_dynamic_tree.html (+ *_aligned_logos/, js/)
├── cap_match/www/tomtom.functional_CEs_to_CAP_SELEX_all_set_thresh_0001.html
└── cistrome_match/www/tomtom.functional_CEs_to_cistromeDB_denovo_thresh_0001.html
```

To run with the full dataset, place the files in these folders. Data folders are ignored by `.gitignore`; to commit an additional sample file, use `git add -f <path>`.

---

## Local setup

```bash
git clone https://github.com/pitt-csi/CESeek_shinyapp.git
cd CESeek_shinyapp
pip install -r requirements.txt
shiny run app.py --launch-browser
```

The app runs at http://127.0.0.1:8000. Python 3.10 is recommended.

When you change the app content, update `LAST_UPDATED` near the top of `app.py`; it is shown in the footer.

---

## Deployment (shinyapps.io)

The app is deployed with `rsconnect-python`. See the Posit guide:
https://shiny.posit.co/py/get-started/deploy-cloud.html#shinyapps.io

With credentials configured and the full dataset in place:

```bash
rsconnect deploy shiny ./ --name pitt-csi --title ceportal
```

---

## Citation

If you use this portal in your research, please cite:

> **Fan, J. et al.**
> *Expanding the DNA Motif Lexicon of the Transcriptional Regulatory Code.*
> Nature (2026).
> https://www.nature.com/articles/s41586-026-11356-z

---

## Contact

**Swapnil Keshari**
Center for Systems Immunology, Department of Immunology, University of Pittsburgh
📧 [swk25@pitt.edu](mailto:swk25@pitt.edu)

---

## Acknowledgments

This work was supported by the National Institutes of Health (NIH):

* ROR: https://ror.org/01cwqze88
* Grant numbers: **5U01HG012041**, **RC2DK122376**
