import os
import sys
import html
from dotenv import load_dotenv
import langextract as lx

load_dotenv()

CONFIG = {
    "title": "LangExtract Regulatory Compliance Parser",
    "prompt_description": (
        "Extract every distinct safety requirement from the provided regulatory text. "
        "For each requirement found, identify the exact reference clause, the type of machine it applies to, "
        "the specific action required, the hazards it addresses, and whether the rule is mandatory ('shall', 'must'). "
        "Ensure all extractions map cleanly back to the original text."
    ),
    "examples": [
        lx.data.ExampleData(
            text="1910.212(a)(1) Types of guarding. One or more methods of machine guarding shall be provided to protect the operator and other employees in the machine area from hazards such as those created by point of operation, ingoing nip points, rotating parts, flying chips and sparks. Examples of guarding methods are-barrier guards, two-hand tripping devices, electronic safety devices, etc.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="Requirement",
                    extraction_text="One or more methods of machine guarding shall be provided to protect the operator and other employees",
                    description="The main action required by the regulation",
                    attributes={
                        "reference_clause": "1910.212(a)(1)",
                        "machine_type": "All machines",
                        "regulatory_requirement": "Provide machine guarding",
                        "hazards_addressed": ["point of operation", "ingoing nip points", "rotating parts", "flying chips", "sparks"],
                        "is_mandatory": True
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text="1910.212(a)(3)(ii) The point of operation of machines whose operation exposes an employee to injury, shall be guarded. The guarding device shall be in conformity with any appropriate standards therefor, or, in the absence of applicable specific standards, shall be so designed and constructed as to prevent the operator from having any part of his body in the danger zone during the operating cycle.",
            extractions=[
                lx.data.Extraction(
                    extraction_class="Requirement",
                    extraction_text="The point of operation of machines whose operation exposes an employee to injury, shall be guarded.",
                    description="The main action required by the regulation",
                    attributes={
                        "reference_clause": "1910.212(a)(3)(ii)",
                        "machine_type": "Machines exposing employees to injury at point of operation",
                        "regulatory_requirement": "Guard the point of operation to prevent body parts from entering danger zone",
                        "hazards_addressed": ["point of operation exposure"],
                        "is_mandatory": True
                    }
                ),
            ]
        ),
    ],
    "model_id": "gemini-2.5-flash-lite",
    "input_file": "sample_input.txt",
    "output_file": "regulatory_extraction_report.html",
    "extraction_class": "Requirement"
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
