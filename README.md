# CE Portal — Cell Explorer for B Cell Research

The **CE Portal** is an interactive Shiny application for exploring human B cell gene regulatory networks (GRNs) and cellular dynamics, developed by the **Center for Systems Immunology (CSI)** at the University of Pittsburgh.

**Live Application:**  
https://pitt-csi.shinyapps.io/ceportal/

---

## Overview

The CE Portal provides researchers with an interactive interface to analyze and visualize gene regulatory networks in human B cells. The platform enables exploration of transcriptional programs, regulatory interactions, and cellular state dynamics that underlie B cell activation, differentiation, and fate decisions.

---

## Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/pitt-csi/CESeek_shinyapp.git
```

### 2. Install dependencies

### 3. Run the application locally

```bash
shiny run app.py
```

---

## Deployment

### Deploy to ShinyApps.io

This application is deployed using `rsconnect-python`.

#### Setup Instructions

For detailed setup and configuration, refer to the Posit Shiny deployment guide:
[https://shiny.posit.co/py/get-started/deploy-cloud.html#shinyapps.io](https://shiny.posit.co/py/get-started/deploy-cloud.html#shinyapps.io)

#### Deployment Command

Once `rsconnect-python` is configured with your ShinyApps.io credentials, deploy the app using:

```bash
rsconnect deploy shiny ./ --name pitt-csi --title ceportal
```

---

## About the Research

The CE Portal is developed by the **Center for Systems Immunology (CSI)** at the University of Pittsburgh.

---

## Citation

If you use this portal in your research, please cite the following preprint:

> **Fan, J. et al.**
> *Expanding the DNA Motif Lexicon of the Transcriptional Regulatory Code*
> bioRxiv (2025).
> [https://www.biorxiv.org/content/10.1101/2025.07.09.662874v1](https://www.biorxiv.org/content/10.1101/2025.07.09.662874v1)

---

## Contact

For questions, feedback, or issues related to the CE Portal, please contact:

**Swapnil Keshari**
Center for Systems Immunology
University of Pittsburgh
Department of Immunology
📧 [swk25@pitt.edu](mailto:swk25@pitt.edu)

---

## Acknowledgments

This work was supported by the National Institutes of Health (NIH):

* ROR: [https://ror.org/01cwqze88](https://ror.org/01cwqze88)
* Grant numbers: **5U01HG012041**, **RC2DK122376**
