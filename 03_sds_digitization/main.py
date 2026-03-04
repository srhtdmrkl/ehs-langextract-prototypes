import os
import sys
import html
from dotenv import load_dotenv
import langextract as lx

load_dotenv()

CONFIG = {
    "title": "LangExtract SDS Parser Prototype",
    "prompt_description": (
        "Extract the core chemical information from the given Safety Data Sheet (SDS) text. "
        "Locate the chemical/product name, the primary CAS number (if present), the Signal Word (e.g., Warning, Danger, or None), "
        "any GHS Hazard Statements listed (e.g., Highly flammable, Causes skin irritation), and any incompatible materials listed."
    ),
    "examples": [
        lx.data.ExampleData(
            text="""Product Name: Industrial Degreaser Pro
Product Code: IDP-774
SECTION 2: HAZARD IDENTIFICATION
Signal Word: DANGER
SECTION 3: COMPOSITION
Sodium Hydroxide       1310-73-2
SECTION 8: EXPOSURE CONTROLS
Skin Protection: Wear chemical-resistant gloves.
SECTION 10: STABILITY AND REACTIVITY
Incompatible Materials: Strong oxidizing agents, acids.""",
            extractions=[
                lx.data.Extraction(
                    extraction_class="ChemicalHazard",
                    extraction_text="Product Name: Industrial Degreaser Pro",
                    description="Chemical hazard and handling data",
                    attributes={
                        "chemical_name": "Industrial Degreaser Pro",
                        "cas_number": "1310-73-2",
                        "signal_word": "DANGER",
                        "ghs_hazard_statements": ["Causes severe skin burns and eye damage", "May be fatal if swallowed and enters airways", "Flammable liquid and vapor"],
                        "incompatible_materials": ["Strong oxidizing agents", "acids"]
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text="""1. IDENTIFICATION OF THE SUBSTANCE
Product Identifier: Rust-Off Penetrating Oil
2. HAZARDS IDENTIFICATION
Signal Word: Warning
3. COMPOSITION
Name: Distillates (petroleum), hydrotreated light
CAS#: 64742-47-8
8. EXPOSURE CONTROLS
Eyes: Safety glasses with side shields are recommended.
Hands: Wear protective gloves.
10. STABILITY
Conditions to Avoid: Heat, sparks, flames.
Materials to Avoid: Strong oxidizers.""",
            extractions=[
                lx.data.Extraction(
                    extraction_class="ChemicalHazard",
                    extraction_text="Product Identifier: Rust-Off Penetrating Oil",
                    description="Chemical hazard and handling data",
                    attributes={
                        "chemical_name": "Rust-Off Penetrating Oil",
                        "cas_number": "64742-47-8",
                        "signal_word": "Warning",
                        "ghs_hazard_statements": ["Extremely flammable aerosol", "Contains gas under pressure", "may explode if heated"],
                        "incompatible_materials": ["Strong oxidizers"]
                    }
                )
            ]
        )
    ],
    "model_id": "gemini-2.5-flash-lite",
    "input_file": "sample_input.txt",
    "output_file": "sds_extraction_report.html",
    "extraction_class": "ChemicalHazard"
}


def run_extraction(config):
    print(f"Initializing LangExtract for: {config['title']}")

    api_key = os.environ.get("LANGEXTRACT_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: Please set the LANGEXTRACT_API_KEY or GEMINI_API_KEY environment variable.")
        sys.exit(1)

    input_file = config["input_file"]
    print(f"Reading '{input_file}'...")
    try:
        with open(input_file, "r") as f:
            raw_text = f.read()
            if "---" in raw_text:
                documents = [lx.data.Document(text=text.strip()) for text in raw_text.split("---") if text.strip()]
            else:
                documents = [lx.data.Document(text=raw_text.strip())]
    except FileNotFoundError:
        print(f"Error: {input_file} not found.")
        sys.exit(1)

    print(f"Processing {len(documents)} document(s)...")

    try:
        results = lx.extract(
            text_or_documents=documents,
            prompt_description=config["prompt_description"],
            examples=config.get("examples"),
            api_key=api_key,
            model_id=config["model_id"],
            extraction_passes=config.get("extraction_passes", 1)
        )
    except Exception as e:
        print(f"Extraction failed: {e}")
        sys.exit(1)

    print("Generating HTML Visualization...")
    html_output = f"<html><body style='font-family: sans-serif; max-width: 900px; margin: auto; padding: 20px;'>"
    html_output += f"<h1>{config['title']}</h1>"

    for i, doc in enumerate(results):
        html_output += f"<h2>Document {i+1}</h2>"
        viz_html = lx.visualize(doc)
        escaped_viz_html = html.escape(viz_html, quote=True)
        html_output += f"<iframe srcdoc=\"{escaped_viz_html}\" width='100%' height='600px' style='border: 1px solid #ddd; border-radius: 8px;'></iframe>"
        html_output += "<hr style='margin: 40px 0; border: 0; border-top: 1px solid #ccc;'>"

    html_output += "</body></html>"

    output_filename = config["output_file"]
    with open(output_filename, "w") as f:
        f.write(html_output)

    print(f"Extraction complete! Visual report saved to {output_filename}")

    total_extractions = sum(len(doc.extractions) for doc in results if doc.extractions)
    print(f"Successfully extracted {total_extractions} total '{config['extraction_class']}' entities.")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run_extraction(CONFIG)
