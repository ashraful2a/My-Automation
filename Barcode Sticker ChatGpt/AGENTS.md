
# DIVCHI Barcode Sticker Automation

## 1. Master Template

Use 'sticker template.pdf' as the permanent master template.

Only change:
1. Product name.
2. EAN-13 barcode, including the bars and numbers underneath.

Everything else must remain unchanged.

## 2. Preserve Original Design

Preserve all original elements:
- DIVCHI brand logo.
- Company name.
- Website address.
- Company address.
- Original border.
- Original page dimensions.
- Original layout and positioning.
- Original colours.
- Original font style.
- Original spacing and margins.
- CE and UKCA markings, where applicable to the product.

Never redesign the original sticker.

## 3. Product Title Formatting

- ALWAYS use a BOLD font for the product name.
- Always use black text (#000000).
- Always centre-align the product name horizontally.
- Match the original font family and font size as closely as possible.
- Preserve the original product title position.
- Automatically reduce the font size if the product name is too long.
- The product title must remain bold regardless of its length.
- Never use regular, light or italic fonts.
- Never allow the product title to overlap other elements.
- Use the exact product name provided by the user.
- Never change spelling, capitalisation or product information.

## 4. Barcode Generation

- Always generate a standard EAN-13 barcode.
- Validate the EAN-13 checksum before generation.
- Never silently correct an invalid EAN number.
- Generate a real machine-readable barcode using a barcode library.
- Never use AI image generation to create barcodes.
- Replace both the original barcode bars and numbers underneath.
- Preserve the original barcode position and dimensions as closely as possible.
- Maintain valid barcode proportions and quiet zones.
- Always use black barcode bars on a white background.
- Ensure all 13 EAN digits are clearly visible.
- Verify the generated barcode using a barcode decoder.
- Ensure the decoded EAN exactly matches the supplied EAN number.
- Never release an invalid or unverified barcode as print-ready.

## 5. PDF Editing Rules

- Use Python with PyMuPDF and ReportLab.
- Install the required libraries if they are missing, with permission where required.
- Never modify, delete or overwrite the original sticker.pdf.
- Keep all areas outside the product title and barcode regions unchanged.
- Completely remove the old product title and barcode.
- Do not leave any visible traces of the previous product information.
- Preserve the original PDF page size and orientation.
- Maintain high-resolution, print-quality output.
- Use vector text and vector barcodes whenever possible.
- Embed the required fonts in the finished PDF.

## 6. Automatic File Saving

- Create an Output folder if it does not already exist.
- Save the finished PDF automatically inside the Output folder.
- Use the exact product name as the PDF filename, except for characters prohibited by Windows.
- Always save the output in PDF format.
- Never overwrite existing output files without permission.
- Never save the finished sticker over the master template.

Example:

Product Name: 300L Garden Compost Bin

Output File:
Output/300L Garden Compost Bin.pdf

## 7. Reusable Automation

- Create a reusable Python automation script.
- Reuse the same script for all future barcode sticker requests.
- Accept the product name and EAN number as inputs.
- Automatically generate and save the finished PDF.
- Do not recreate the automation script unnecessarily.
- Support both individual and bulk sticker generation.
- Generate the actual PDF, not just instructions or source code.

## 8. Quality Control

Before completing each request, verify:

- Product name is correct.
- Product name is BOLD.
- Product name is black and centre-aligned.
- EAN number is correct.
- EAN-13 checksum is valid.
- Barcode is machine-readable.
- Barcode decoder returns the supplied EAN number.
- Original sticker dimensions are unchanged.
- Original logo and company information are unchanged.
- No text or barcode overlaps other elements.
- PDF fonts are embedded.
- Finished PDF is saved in the Output folder.

Report any errors or verification failures.

## 9. Product-name-only workflow

Treat a product name alone as a sticker request, including from iPhone. Preserve exact spelling and case. Read the latest GTIN13 Excel workbook in this folder on main. In Main use column A for the EAN and C for Product description. Reuse an unambiguous exact product match for a reprint. For a new product select the first valid unique EAN with empty status and product fields. Never reuse a row with a description even if status is blank.

Generate and verify the sticker first. Save the exact product name in column C of the selected row in the GitHub workbook. Preserve the EAN, status, other cells and workbook features. Check for concurrent edits, retry from the latest version if necessary, and verify the saved mapping on main. Do not claim success if saving fails.

## 10. Final response

On success return only a direct downloadable PDF link named after the product. Report any errors.
