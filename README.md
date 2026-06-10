# DocuExtract | Document Intelligence Console

An automated, full-stack Document Intelligence and OCR Extraction platform. It parses layout coordinates from unstructured documents (invoices, receipts, intake forms) using spatial line-clustering algorithms and regex templates to reconstruct tabular spreadsheets and extract key-value data.

Built with a decoupled **FastAPI** backend and an interactive **Tailwind CSS** dashboard featuring canvas coordinate bounding box overlays.

---

## 🚀 Key Features

* **Interactive OCR Bounding Canvas**: Renders document text structures in HTML using absolute positioning coordinates, highlighting key-values, headers, and cells.
* **Canvas Tooltip Inspector**: Displays specific parsed text values, OCR classes, and boundary dimensions ($x, y, w, h$) when hovering over active boxes.
* **Spatial Line-Clustering Engine**: Algorithmic clustering that merges adjacent disjointed OCR words into readable sentences.
* **Tabular Spreadsheet Reconstruction**: Grouping and sorting engine that reassembles item tables from loose cell segments.
* **Document Ingestion Hub**: File uploader and selector supporting receipt, form, and invoice templates.

---

## 📊 Algorithmic Specifications

DocuExtract utilizes non-visual spatial layout analysis to map OCR bounding boxes into structured data blocks:

### 1. Spatial Line-Clustering Algorithm
Disjointed OCR text elements $\mathbf{t}_i = (x_i, y_i, w_i, h_i, \text{text}_i)$ are grouped into horizontal lines using a vertical proximity threshold $\epsilon_y$:

$$\text{Group}(i, j) \iff |y_i - y_j| \le \epsilon_y$$

For each clustered group, elements are sorted by their horizontal axis coordinate:
$$\text{Line}_k = \text{Sort}_x\left(\{\mathbf{t}_i \mid \mathbf{t}_i \in \text{Group}_k\}\right)$$

The final readable sentence is formed by joining the sorted segments, while the boundary box coordinates are aggregated:
$$X_{\min} = \min(x_i), \quad X_{\max} = \max(x_i + w_i), \quad Y_{\min} = \min(y_i)$$
$$W_{\text{line}} = X_{\max} - X_{\min}, \quad H_{\text{line}} = \max(h_i)$$

### 2. Table Row-Column Reconstruction
To reconstruct tabular item cells, the engine filters elements of type `table-header` and `table-cell`. Rows are clustered vertically:
$$\text{Row}_r \iff |y_a - y_b| \le \epsilon_{\text{cell}}$$
Cells within each row are sorted horizontally:
$$\text{Row}_r = \text{Sort}_x\left(\{\mathbf{t}_c \mid \mathbf{t}_c \in \text{Row}_r\}\right)$$
Reconstructed columns are mapped directly by indexing cell positions.

---

## 🛠️ API Routing Specification

The FastAPI backend exposes the following RESTful endpoints:

### 1. `GET /api/presets`
Retrieves list of available mock preset documents (Retail Invoice, Patient Form, Expense Receipt).

### 2. `POST /api/extract`
Accepts a preset ID and returns structured JSON containing bounding boxes and tabular arrays.

**Request Body (JSON):**
```json
{
  "preset_id": "acme_retail_invoice"
}
```

**Response Body (JSON):**
```json
{
  "title": "Acme Systems Retail Invoice",
  "type": "invoice",
  "key_values": {
    "document_id": "INV-9921",
    "date": "2026-06-10",
    "total_amount": "$5,900.00",
    "extracted_name": "Wayne Enterprises"
  },
  "table": [
    ["Item Description", "Qty", "Price", "Amount"],
    ["Cyber Shield Firewall Pro", "2", "$1,200.00", "$2,400.00"],
    ["Enterprise Cloud Setup", "1", "$3,500.00", "$3,500.00"]
  ],
  "raw_elements": [
    {"text": "INVOICE", "x": 50, "y": 40, "w": 100, "h": 20, "type": "header"}
  ]
}
```

### 3. `POST /api/upload`
Accepts a raw document upload, auto-maps it to the closest template profile, and executes OCR extraction.

---

## 📦 Local Installation & Setup

### Step 1: Clone and Navigate
```bash
git clone https://github.com/atmojof/document-intelligence.git
cd document-intelligence
```

### Step 2: Set up Virtual Environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run Application
```bash
python main.py
```
Open [http://localhost:8000](http://localhost:8000) in your web browser.

---

## 🐳 Docker Support

To run the application inside an isolated Docker container:

```bash
# Build Image
docker build -t document-intelligence .

# Run Container
docker run -p 8000:8000 document-intelligence
```
