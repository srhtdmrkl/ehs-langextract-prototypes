import os
import sys
import html
from dotenv import load_dotenv
import langextract as lx

load_dotenv()

CONFIG = {
    "title": "LangExtract Audit Triage Prototype",
    "prompt_description": (
        "Act as an EHS Triage engine. Read the unstructured inspector notes and extract actionable "
        "mitigation tickets (ActionItems). Categorize the type of finding, assess the hazard severity "
        "(Critical, High, Medium, Low), write a clean, imperative recommended action, determine which "
        "department should fix it (e.g., Maintenance, IT, EHS, Operations), and list any equipment involved."
    ),
    "examples": [
        lx.data.ExampleData(
            text="Walked the north warehouse and saw a forklift leaking hydraulic fluid near rack 4. It's a slip hazard and needs to be cleaned up ASAP. The forklift also needs to be taken out of service to fix the blown seal.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="ActionItem",
                    extraction_text="forklift leaking hydraulic fluid near rack 4. It's a slip hazard and needs to be cleaned up ASAP. The forklift also needs to be taken out of service to fix the blown seal.",
                    description="A structured mitigation task based on an audit finding",
                    attributes={
                        "finding_type": "Spill/Leak",
                        "hazard_severity": "High",
                        "recommended_action": "Clean up hydraulic fluid near rack 4 and take forklift out of service for seal repair.",
                        "assignee_department": "Maintenance",
                        "equipment_involved": ["Forklift", "Rack 4"]
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text="The fire extinguisher in the breakroom hasn't been inspected since last year. Tag is out of date. Someone from EHS needs to get the vendor out here.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="ActionItem",
                    extraction_text="fire extinguisher in the breakroom hasn't been inspected since last year. Tag is out of date. Someone from EHS needs to get the vendor out here.",
                    description="A structured mitigation task based on an audit finding",
                    attributes={
                        "finding_type": "Fire/Life Safety",
                        "hazard_severity": "Medium",
                        "recommended_action": "Contact vendor to perform annual inspection on breakroom fire extinguisher.",
                        "assignee_department": "EHS",
                        "equipment_involved": ["Fire Extinguisher"]
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text="Someone left a coffee cup on top of the filing cabinet in the hallway. Need to toss it before it spills.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="ActionItem",
                    extraction_text="Someone left a coffee cup on top of the filing cabinet in the hallway. Need to toss it before it spills.",
                    description="A structured mitigation task based on an audit finding",
                    attributes={
                        "finding_type": "Housekeeping",
                        "hazard_severity": "Low",
                        "recommended_action": "Discard coffee cup left on hallway filing cabinet.",
                        "assignee_department": "Facilities",
                        "equipment_involved": []
                    }
                )
            ]
        )
    ],
    "model_id": "gemini-2.5-flash-lite",
    "input_file": "sample_input.txt",
    "output_file": "audit_extraction_report.html",
    "extraction_class": "ActionItem"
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
