import re

# Database of mock document layouts representing OCR spatial scanner logs
# Canvas view bounds: Width 500px, Height 400px
MOCK_DOCUMENTS = {
    "acme_retail_invoice": {
        "title": "Acme Systems Retail Invoice",
        "type": "invoice",
        "elements": [
            {"text": "INVOICE", "x": 50, "y": 40, "w": 100, "h": 20, "type": "header"},
            {"text": "Invoice No:", "x": 50, "y": 80, "w": 70, "h": 12, "type": "label"},
            {"text": "INV-9921", "x": 130, "y": 80, "w": 80, "h": 12, "type": "value"},
            {"text": "Date:", "x": 50, "y": 100, "w": 40, "h": 12, "type": "label"},
            {"text": "2026-06-10", "x": 100, "y": 100, "w": 80, "h": 12, "type": "value"},
            {"text": "Bill To:", "x": 50, "y": 130, "w": 50, "h": 12, "type": "label"},
            {"text": "Wayne Enterprises", "x": 110, "y": 130, "w": 150, "h": 12, "type": "value"},
            
            # Table Headers
            {"text": "Item Description", "x": 50, "y": 180, "w": 180, "h": 15, "type": "table-header"},
            {"text": "Qty", "x": 250, "y": 180, "w": 40, "h": 15, "type": "table-header"},
            {"text": "Price", "x": 310, "y": 180, "w": 60, "h": 15, "type": "table-header"},
            {"text": "Amount", "x": 390, "y": 180, "w": 70, "h": 15, "type": "table-header"},
            
            # Row 1
            {"text": "Cyber Shield Firewall Pro", "x": 50, "y": 210, "w": 180, "h": 15, "type": "table-cell"},
            {"text": "2", "x": 250, "y": 210, "w": 40, "h": 15, "type": "table-cell"},
            {"text": "$1,200.00", "x": 310, "y": 210, "w": 60, "h": 15, "type": "table-cell"},
            {"text": "$2,400.00", "x": 390, "y": 210, "w": 70, "h": 15, "type": "table-cell"},
            
            # Row 2
            {"text": "Enterprise Cloud Setup", "x": 50, "y": 235, "w": 180, "h": 15, "type": "table-cell"},
            {"text": "1", "x": 250, "y": 235, "w": 40, "h": 15, "type": "table-cell"},
            {"text": "$3,500.00", "x": 310, "y": 235, "w": 60, "h": 15, "type": "table-cell"},
            {"text": "$3,500.00", "x": 390, "y": 235, "w": 70, "h": 15, "type": "table-cell"},
            
            # Totals
            {"text": "Total Due:", "x": 300, "y": 280, "w": 70, "h": 15, "type": "summary-label"},
            {"text": "$5,900.00", "x": 380, "y": 280, "w": 80, "h": 15, "type": "summary-value"}
        ]
    },
    
    "medica_intake_form": {
        "title": "Medica Care Patient Intake Form",
        "type": "form",
        "elements": [
            {"text": "MEDICAL INTAKE FORM", "x": 50, "y": 40, "w": 250, "h": 20, "type": "header"},
            {"text": "Patient Name:", "x": 50, "y": 80, "w": 80, "h": 12, "type": "label"},
            {"text": "Bruce Wayne", "x": 140, "y": 80, "w": 120, "h": 12, "type": "value"},
            {"text": "DOB:", "x": 300, "y": 80, "w": 40, "h": 12, "type": "label"},
            {"text": "1989-10-24", "x": 350, "y": 80, "w": 100, "h": 12, "type": "value"},
            {"text": "Symptoms:", "x": 50, "y": 115, "w": 70, "h": 12, "type": "label"},
            {"text": "Acute insomnia and joint strain", "x": 130, "y": 115, "w": 320, "h": 12, "type": "value"},
            {"text": "Insurance Carrier:", "x": 50, "y": 150, "w": 120, "h": 12, "type": "label"},
            {"text": "Gotham Shield", "x": 180, "y": 150, "w": 150, "h": 12, "type": "value"},
            {"text": "Policy Number:", "x": 50, "y": 180, "w": 100, "h": 12, "type": "label"},
            {"text": "INS-88127-A", "x": 160, "y": 180, "w": 150, "h": 12, "type": "value"},
            {"text": "Blood Type:", "x": 50, "y": 210, "w": 80, "h": 12, "type": "label"},
            {"text": "O Negative", "x": 140, "y": 210, "w": 100, "h": 12, "type": "value"}
        ]
    },
    
    "corporate_travel_receipt": {
        "title": "Grand Hotel Corporate Expense Receipt",
        "type": "receipt",
        "elements": [
            {"text": "GRAND HOTEL JAKARTA", "x": 100, "y": 30, "w": 250, "h": 20, "type": "header"},
            {"text": "Receipt ID:", "x": 50, "y": 80, "w": 70, "h": 12, "type": "label"},
            {"text": "RX-00921", "x": 130, "y": 80, "w": 80, "h": 12, "type": "value"},
            {"text": "Stay Date:", "x": 50, "y": 105, "w": 65, "h": 12, "type": "label"},
            {"text": "2026-06-05", "x": 125, "y": 105, "w": 90, "h": 12, "type": "value"},
            
            # Table Headers
            {"text": "Expense Item", "x": 50, "y": 150, "w": 180, "h": 15, "type": "table-header"},
            {"text": "Qty", "x": 250, "y": 150, "w": 40, "h": 15, "type": "table-header"},
            {"text": "Price", "x": 310, "y": 150, "w": 60, "h": 15, "type": "table-header"},
            {"text": "Amount", "x": 390, "y": 150, "w": 70, "h": 15, "type": "table-header"},
            
            # Row 1
            {"text": "Deluxe Room Charge", "x": 50, "y": 180, "w": 180, "h": 15, "type": "table-cell"},
            {"text": "1", "x": 250, "y": 180, "w": 40, "h": 15, "type": "table-cell"},
            {"text": "$180.00", "x": 310, "y": 180, "w": 60, "h": 15, "type": "table-cell"},
            {"text": "$180.00", "x": 390, "y": 180, "w": 70, "h": 15, "type": "table-cell"},
            
            # Row 2
            {"text": "Airport Transfer Taxi", "x": 50, "y": 205, "w": 180, "h": 15, "type": "table-cell"},
            {"text": "1", "x": 250, "y": 205, "w": 40, "h": 15, "type": "table-cell"},
            {"text": "$35.00", "x": 310, "y": 205, "w": 60, "h": 15, "type": "table-cell"},
            {"text": "$35.00", "x": 390, "y": 205, "w": 70, "h": 15, "type": "table-cell"},
            
            # Totals
            {"text": "Total Tax:", "x": 300, "y": 245, "w": 70, "h": 12, "type": "summary-label"},
            {"text": "$21.50", "x": 380, "y": 245, "w": 80, "h": 12, "type": "summary-value"},
            
            {"text": "Total Paid:", "x": 300, "y": 270, "w": 70, "h": 15, "type": "summary-label"},
            {"text": "$236.50", "x": 380, "y": 270, "w": 80, "h": 15, "type": "summary-value"}
        ]
    }
}

def cluster_text_lines(elements, epsilon_y=6):
    """
    Algorithmic Spatial Line-Clustering.
    - Groups text blocks into horizontal sentences/lines by matching Y-coordinate margins.
    - Sorts sub-elements by X-coordinate to reconstruct natural reading structures.
    """
    # Sort elements by Y coordinate
    sorted_elements = sorted(elements, key=lambda e: e['y'])
    
    lines = []
    current_line = []
    current_y = None
    
    for e in sorted_elements:
        if current_y is None:
            current_y = e['y']
            current_line.append(e)
        elif abs(e['y'] - current_y) <= epsilon_y:
            current_line.append(e)
        else:
            # Save the completed line, sorted by X
            sorted_line = sorted(current_line, key=lambda x: x['x'])
            lines.append(sorted_line)
            # Start new line
            current_line = [e]
            current_y = e['y']
            
    if current_line:
        sorted_line = sorted(current_line, key=lambda x: x['x'])
        lines.append(sorted_line)
        
    # Reconstruct text lines
    reconstructed_sentences = []
    for line in lines:
        sentence = " ".join([e['text'] for e in line])
        # Find bounds of the sentence
        min_x = min(e['x'] for e in line)
        max_x = max(e['x'] + e['w'] for e in line)
        min_y = min(e['y'] for e in line)
        max_h = max(e['h'] for e in line)
        
        reconstructed_sentences.append({
            "sentence": sentence,
            "x": min_x,
            "y": min_y,
            "w": max_x - min_x,
            "h": max_h
        })
        
    return reconstructed_sentences

def parse_key_value_pairs(full_text):
    """Parse key values using regular expressions."""
    # Match ID values (invoices, forms, receipts)
    inv_match = re.search(r'(?:Invoice No:|Receipt ID:|Policy Number:)\s*(\S+)', full_text, re.IGNORECASE)
    date_match = re.search(r'(?:Date:|DOB:|Stay Date:)\s*([\d-]+)', full_text, re.IGNORECASE)
    total_match = re.search(r'(?:Total Due:|Total Paid:)\s*\$([\d,.]+)', full_text, re.IGNORECASE)
    patient_match = re.search(r'Patient Name:\s*([A-Za-z\s]+?)(?:\s+DOB:|$)', full_text)
    
    return {
        "document_id": inv_match.group(1) if inv_match else "N/A",
        "date": date_match.group(1) if date_match else "N/A",
        "total_amount": f"${total_match.group(1)}" if total_match else "N/A",
        "extracted_name": patient_match.group(1).strip() if patient_match else "N/A"
    }

def reconstruct_tables(elements):
    """
    Cluster table-cell elements into rows and columns to reconstruct the spreadsheet items table.
    """
    table_elements = [e for e in elements if e['type'] in ['table-header', 'table-cell']]
    if not table_elements:
        return []
        
    # Group by Y axis (tolerance epsilon = 6)
    sorted_elements = sorted(table_elements, key=lambda e: e['y'])
    rows = []
    current_row = []
    current_y = None
    
    for e in sorted_elements:
        if current_y is None:
            current_y = e['y']
            current_row.append(e)
        elif abs(e['y'] - current_y) <= 6:
            current_row.append(e)
        else:
            rows.append(sorted(current_row, key=lambda x: x['x']))
            current_row = [e]
            current_y = e['y']
            
    if current_row:
        rows.append(sorted(current_row, key=lambda x: x['x']))
        
    # Map row arrays into cell descriptors
    table_data = []
    for r in rows:
        cells = [c['text'] for c in r]
        # Skip headers or separate them based on length/type
        table_data.append(cells)
        
    return table_data

def run_document_extraction(preset_id):
    """Run full spatial OCR analysis on chosen preset."""
    if preset_id not in MOCK_DOCUMENTS:
        return None
        
    doc = MOCK_DOCUMENTS[preset_id]
    elements = doc['elements']
    
    # 1. Cluster lines
    clustered_lines = cluster_text_lines(elements)
    
    # 2. Join lines into full document text
    full_text = "\n".join([l['sentence'] for l in clustered_lines])
    
    # 3. Parse regex matches
    key_values = parse_key_value_pairs(full_text)
    
    # 4. Reconstruct tables
    table_cells = reconstruct_tables(elements)
    
    return {
        "title": doc['title'],
        "type": doc['type'],
        "full_text": full_text,
        "key_values": key_values,
        "table": table_cells,
        "raw_elements": elements, # raw coordinates returned to draw overlays in frontend canvas
        "clustered_lines": clustered_lines
    }
