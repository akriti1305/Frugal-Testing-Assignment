import asyncio
import os
import markdown
from playwright.async_api import async_playwright

async def generate_pdf():
    md_path = os.path.abspath('submission/Master_Submission_Document.md')
    html_path = os.path.abspath('submission/Master_Submission_Document.html')
    pdf_path = os.path.abspath('submission/Name_of_Candidate_CollegeName_Roll_Number_DRAFT.pdf')

    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    # Convert markdown to HTML with tables, fenced_code, and nl2br extensions
    html_body = markdown.markdown(
        md_text,
        extensions=['tables', 'fenced_code', 'codehilite', 'nl2br']
    )

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Frugal Testing Technical Submission Dossier</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 14mm 16mm 14mm;
    @bottom-right {{
      content: "Page " counter(page);
      font-size: 8.5pt;
      color: #6e7781;
    }}
    @bottom-left {{
      content: "Frugal Testing × BuildNexTech Technical Evaluation";
      font-size: 8.5pt;
      color: #6e7781;
    }}
  }}
  *, *:before, *:after {{
    box-sizing: border-box;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #1f2328;
    line-height: 1.5;
    font-size: 10pt;
    background: #ffffff;
    margin: 0;
    padding: 0;
  }}
  h1, h2, h3, h4, h5, h6 {{
    color: #0969da;
    font-weight: 600;
    margin-top: 1.3em;
    margin-bottom: 0.4em;
    page-break-after: avoid;
    break-after: avoid;
  }}
  h1 {{
    font-size: 18pt;
    border-bottom: 2px solid #d0d7de;
    padding-bottom: 0.25em;
    color: #1f2328;
    margin-top: 0.8em;
  }}
  h2 {{
    font-size: 14pt;
    border-bottom: 1px solid #d0d7de;
    padding-bottom: 0.2em;
    color: #0969da;
  }}
  h3 {{
    font-size: 12pt;
    color: #1f2328;
  }}
  h4 {{
    font-size: 10.5pt;
    color: #24292f;
  }}
  p, ul, ol {{
    margin-top: 0;
    margin-bottom: 0.7em;
  }}
  li {{
    margin-bottom: 0.3em;
  }}
  table {{
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    font-size: 9pt;
    page-break-inside: avoid;
    break-inside: avoid;
    table-layout: fixed;
    word-wrap: break-word;
  }}
  table, th, td {{
    border: 1px solid #d0d7de;
  }}
  th {{
    background-color: #f6f8fa;
    color: #1f2328;
    font-weight: 600;
    padding: 5px 8px;
    text-align: left;
  }}
  td {{
    padding: 5px 8px;
    vertical-align: top;
    word-break: break-word;
  }}
  tr:nth-child(even) {{
    background-color: #fafbfc;
  }}
  pre {{
    background-color: #f6f8fa;
    border-radius: 5px;
    padding: 10px;
    overflow-x: hidden;
    font-size: 8pt;
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
    border: 1px solid #d0d7de;
    page-break-inside: avoid;
    break-inside: avoid;
    line-height: 1.35;
    white-space: pre-wrap;
    word-break: break-all;
  }}
  code {{
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
    font-size: 8.5pt;
    background-color: #f6f8fa;
    padding: 0.15em 0.3em;
    border-radius: 3px;
    border: 1px solid #eaecef;
    word-break: break-word;
  }}
  pre code {{
    background: transparent;
    padding: 0;
    border: none;
    font-size: 8pt;
  }}
  blockquote {{
    border-left: 3.5px solid #0969da;
    color: #57606a;
    padding: 6px 12px;
    margin: 0.8em 0;
    background-color: #f6f8fa;
    border-radius: 0 4px 4px 0;
  }}
  hr {{
    height: 1px;
    background-color: #d0d7de;
    border: none;
    margin: 1.5em 0;
  }}
  .page-break {{
    page-break-after: always;
    break-after: page;
  }}
  .evidence-box {{
    border: 1.5px dashed #0969da;
    background-color: #f6f8fa;
    padding: 10px 14px;
    border-radius: 6px;
    margin: 0.8em 0 1.2em 0;
    font-size: 8.5pt;
    color: #24292f;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #d0d7de;
    border-radius: 4px;
    margin: 0.5em 0;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
</style>
</head>
<body>
{html_body}
</body>
</html>
"""

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(full_html)

    print(f"Intermediate HTML written to: {html_path}")

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        
        file_url = f"file:///{html_path.replace(os.sep, '/')}"
        await page.goto(file_url, wait_until="networkidle")
        
        await page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={
                "top": "16mm",
                "right": "14mm",
                "bottom": "16mm",
                "left": "14mm"
            }
        )
        await browser.close()

    file_size = os.path.getsize(pdf_path)
    print(f"Successfully generated PDF at: {pdf_path}")
    print(f"File size: {file_size} bytes")

if __name__ == "__main__":
    asyncio.run(generate_pdf())
