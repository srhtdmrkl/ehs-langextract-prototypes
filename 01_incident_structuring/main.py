import os
import sys
import html
from dotenv import load_dotenv
import langextract as lx

load_dotenv()

CONFIG = {
    "title": "EHS Incident Prototypes",
    "prompt_description": (
        "Extract EHS incident details into a standard taxonomy. "
        "For 'event_type', you MUST strictly choose one of: "
        "['Struck by flying object', 'Slip and fall', 'Caught in/under', 'Contact with extreme temperature', 'Exposure to hazardous substance']. "
        "For 'body_part', you MUST strictly choose one of: "
        "['Face/Cheek', 'Ankle', 'Foot/Toe', 'Hand/Finger', 'Torso', 'Multiple Parts']. "
        "For 'injury_type', you MUST strictly choose one of: "
        "['Laceration', 'Sprain/Strain', 'Crushing', 'Burn', 'Contusion']. "
        "Also extract 'immediate_causes' as a list."
    ),
    "examples": [
        lx.data.ExampleData(
            text="The worker was using a grinder without a guard. The disc shattered and a piece struck his left cheek, causing a 2-inch laceration. He was not wearing a face shield.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="Incident",
                    extraction_text="disc shattered and a piece struck his left cheek",
                    description="The main event leading to injury",
                    attributes={
                        "event_type": "Struck by flying object",
                        "body_part": "Face/Cheek",
                        "injury_type": "Laceration",
                        "immediate_causes": ["Missing machine guard", "Missing PPE (Face shield)"]
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text="Employee slipped on an oil spill near the hydraulic press and twisted their ankle. The spill had been reported but not cleaned up.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="Incident",
                    extraction_text="slipped on an oil spill near the hydraulic press and twisted their ankle",
                    description="The main event leading to injury",
                    attributes={
                        "event_type": "Slip and fall",
                        "body_part": "Ankle",
                        "injury_type": "Sprain/Strain",
                        "immediate_causes": ["Housekeeping/Spill", "Delayed maintenance action"]
                    }
                )
            ]
        )
    ],
    "model_id": "gemini-2.5-flash-lite",
    "input_file": "sample_input.txt",
    "output_file": "incident_extraction_report.html",
    "extraction_class": "Incident"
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
