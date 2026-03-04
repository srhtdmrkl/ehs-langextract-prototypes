# Structuring Unstructured EHS Data: 5 Applied Prototypes

**A companion repository to: [Structuring Unstructured EHS Data: Transforming Workflows with Targeted Extraction](https://serhat.bio/insights/structuring-unstructured-ehs-data-with-langextract.html)**

This repository contains five functional Python prototypes demonstrating how to transform unstructured Environment, Health, and Safety (EHS) text into structured, audit-ready data.

## The 5 Prototypes

Each folder contains a standalone Python script (`main.py`) and a sample unstructured text file (`sample_input.txt`). 

### 1. Incident Structuring (`01_incident_structuring`)
*   **The Problem:** Initial injury reports are hurried, colloquial narratives.
*   **The Prototype:** Parses a messy paragraph into standardized Event Types, Body Parts, Injury Types, and Immediate Causes (aligned with frameworks like OSHA/ANSI Z16.2).

### 2. Regulatory Parsing (`02_regulatory_parsing`)
*   **The Problem:** Translating a multi-section regulatory standard (like OSHA 1910.212) into a functional audit checklist requires hours of careful legal interpretation.
*   **The Prototype:** Extracts every mandatory clause from raw regulatory text, outputting distinct, auditable objects with hazard tags and plain-English requirements.

### 3. SDS Digitization (`03_sds_digitization`)
*   **The Problem:** Safety Data Sheets (SDSs) vary wildly in format, making targeted extraction (e.g., extracting regulatory thresholds) an administrative nightmare.
*   **The Prototype:** "Hunts" specific fields (Chemical Name, CAS, GHS Hazard Statements, Incompatible Materials) across varied text blocks, ignoring irrelevant data.

### 4. Relational JSA Extraction (`04_jsa_extraction`)
*   **The Problem:** Standard Operating Procedures (SOPs) are narrative Word documents, but digital execution requires step-by-step Job Safety Analyses (JSAs).
*   **The Prototype:** Parses hierarchical data, turning a narrative paragraph into a sequenced array of `JobStep` objects mapping hazards and controls to specific steps.

### 5. Audit Triage Engine (`05_audit_triage`)
*   **The Problem:** Fast, colloquial inspector notes must be translated into categorized mitigation tickets assigned to specific departments.
*   **The Prototype:** Acts as a natural-language router—categorizing the finding, assessing severity, determining the assignee, and drafting an action item.

## Quickstart: Run it Locally

You can run these prototypes in less than 5 minutes.

### Prerequisites

1.  Python 3.10+ installed.
2.  A [Google Gemini API Key](https://aistudio.google.com/app/apikey) (A free tier key works perfectly).

### Installation

```bash
# Clone the repository
git clone https://github.com/srhtdmrkl/ehs-langextract-prototypes.git
cd ehs-langextract-prototypes

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`

# Install dependencies from requirements.txt
pip install -r requirements.txt
```

### Running a Prototype

Export your API key:
```bash
export GEMINI_API_KEY="your-api-key-here"
```

Each prototype is fully self-contained. Navigate to any prototype directory and run `main.py`:

```bash
cd 01_incident_structuring
python main.py
```
This will read the `sample_input.txt`, process it, and save the output to `incident_extraction_report.html`.

## Production Considerations

These prototypes demonstrate the **extraction layer** in isolation, the step where unstructured text becomes structured, audit-ready JSON. A production deployment involves additional layers that are intentionally outside the scope of this repository:

*   **Document Ingestion:** Real-world EHS documents are PDFs, scanned forms, and photographs, not clean `.txt` files. A production pipeline requires OCR, layout detection, and text cleaning before the extraction layer can operate.
*   **Multi-Language Support:** Global operations generate incident reports, SDSs, and audit findings in dozens of languages. The extraction schemas remain consistent, but the prompts and few-shot examples must be adapted per language.
*   **Validation & Human Review:** In safety-critical contexts, automated extractions should include confidence indicators and a human-in-the-loop review step, particularly for severity assessments and regulatory classifications where a misclassification has downstream consequences.
*   **Platform Integration:** The prototypes output structured data to local HTML reports. Production value comes from writing this data into EHS management platforms (e.g., Intelex, Enablon, SAP EHS) via API, which introduces field mapping, deduplication, and audit trail requirements.