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

    # Convert markdown to HTML with tables, fenced_code, and toc extensions
    html_body = markdown.markdown(
        md_text,
        extensions=['tables', 'fenced_code', 'codehilite', 'toc', 'nl2br']
    )

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Frugal Testing Technical Submission Dossier</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 14mm 18mm 14mm;
    @bottom-right {{
      content: counter(page);
    }}
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #24292f;
    line-height: 1.55;
    font-size: 11pt;
    background: #ffffff;
    margin: 0;
    padding: 0;
  }}
  h1, h2, h3, h4, h5, h6 {{
    color: #0969da;
    font-weight: 600;
    margin-top: 1.4em;
    margin-bottom: 0.5em;
    page-break-after: avoid;
  }}
  h1 {{
    font-size: 20pt;
    border-bottom: 2px solid #eaecef;
    padding-bottom: 0.3em;
    color: #1f2328;
  }}
  h2 {{
    font-size: 15pt;
    border-bottom: 1px solid #eaecef;
    padding-bottom: 0.2em;
  }}
  h3 {{
    font-size: 12.5pt;
  }}
  h4 {{
    font-size: 11pt;
  }}
  p, ul, ol {{
    margin-top: 0;
    margin-bottom: 0.8em;
  }}
  table {{
    border-collapse: collapse;
    width: 100%;
    margin: 1.2em 0;
    font-size: 9.5pt;
    page-break-inside: avoid;
  }}
  table, th, td {{
    border: 1px solid #d0d7de;
  }}
  th {{
    background-color: #f6f8fa;
    color: #24292f;
    font-weight: 600;
    padding: 6px 10px;
    text-align: left;
  }}
  td {{
    padding: 6px 10px;
    vertical-align: top;
  }}
  tr:nth-child(even) {{
    background-color: #fafbfc;
  }}
  pre {{
    background-color: #f6f8fa;
    border-radius: 6px;
    padding: 12px;
    overflow-x: auto;
    font-size: 9pt;
    font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, Courier, monospace;
    border: 1px solid #d0d7de;
    page-break-inside: avoid;
    line-height: 1.4;
  }}
  code {{
    font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, Courier, monospace;
    font-size: 9.5pt;
    background-color: #f6f8fa;
    padding: 0.2em 0.4em;
    border-radius: 3px;
    border: 1px solid #eaecef;
  }}
  pre code {{
    background: transparent;
    padding: 0;
    border: none;
  }}
  blockquote {{
    border-left: 4px solid #0969da;
    color: #57606a;
    padding-left: 14px;
    margin: 1em 0;
  }}
  hr {{
    height: 1px;
    background-color: #d0d7de;
    border: none;
    margin: 1.8em 0;
  }}
  .page-break {{
    page-break-after: always;
    break-after: page;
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
        
        # Open the HTML file
        file_url = f"file:///{html_path.replace(os.sep, '/')}"
        await page.goto(file_url, wait_until="networkidle")
        
        # Generate the PDF
        await page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={
                "top": "18mm",
                "right": "14mm",
                "bottom": "18mm",
                "left": "14mm"
            }
        )
        await browser.close()

    print(f"Successfully generated PDF at: {pdf_path}")
    print(f"File size: {os.path.getsize(pdf_path)} bytes")

if __name__ == "__main__":
    asyncio.run(generate_pdf())

