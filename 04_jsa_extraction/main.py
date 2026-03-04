import os
import sys
import html
from dotenv import load_dotenv
import langextract as lx

load_dotenv()

CONFIG = {
    "title": "LangExtract JSA/SOP Parser Prototype",
    "prompt_description": (
        "Extract a sequential list of Job Steps from the provided narrative Standard Operating Procedure (SOP). "
        "For each distinct step, identify the sequential step number, summarize the core action being performed, "
        "list any explicit hazards mentioned during that step, and list the specific safety controls or PPE required to mitigate them."
    ),
    "examples": [
        lx.data.ExampleData(
            text="First, the operator must manually lift the 50lb motor casing onto the workbench. Ensure you use team-lifting or a mechanical hoist to avoid back strain.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="JobStep",
                    extraction_text="First, the operator must manually lift the 50lb motor casing onto the workbench. Ensure you use team-lifting or a mechanical hoist to avoid back strain.",
                    description="A distinct step in a work procedure",
                    attributes={
                        "step_number": 1,
                        "action_description": "Manually lift the 50lb motor casing onto the workbench.",
                        "associated_hazards": ["Back strain from heavy lifting"],
                        "required_controls": ["Use team-lifting", "Use a mechanical hoist"]
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text="Next, use the angle grinder to smooth the edges of the casing. Flying metal sparks are a major risk here, so a full face shield and fire-retardant apron are mandatory. Make sure the area is clear of flammable materials.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="JobStep",
                    extraction_text="Next, use the angle grinder to smooth the edges of the casing. Flying metal sparks are a major risk here, so a full face shield and fire-retardant apron are mandatory. Make sure the area is clear of flammable materials.",
                    description="A distinct step in a work procedure",
                    attributes={
                        "step_number": 2,
                        "action_description": "Use the angle grinder to smooth the edges of the casing.",
                        "associated_hazards": ["Flying metal sparks", "Fire hazard"],
                        "required_controls": ["Wear full face shield", "Wear fire-retardant apron", "Clear area of flammable materials"]
                    }
                )
            ]
        )
    ],
    "model_id": "gemini-2.5-flash-lite",
    "input_file": "sample_input.txt",
    "output_file": "jsa_extraction_report.html",
    "extraction_class": "JobStep"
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
