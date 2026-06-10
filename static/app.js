document.addEventListener("DOMContentLoaded", async () => {
    await fetchPresets();
});

// Fetch preset templates on load
async function fetchPresets() {
    try {
        const response = await fetch('/api/presets');
        if (!response.ok) throw new Error("Failed to load document presets.");
        const presets = await response.json();

        const select = document.getElementById("preset-select");
        select.innerHTML = '';

        presets.forEach(p => {
            const opt = document.createElement("option");
            opt.value = p.id;
            opt.innerText = p.title;
            select.appendChild(opt);
        });

        // Trigger load for first preset
        if (presets.length > 0) {
            select.value = presets[0].id;
            loadPresetDocument(presets[0].id);
        }
    } catch (err) {
        console.error(err);
    }
}

// Fetch spatial extraction report for selected preset
async function loadPresetDocument(presetId) {
    try {
        const response = await fetch('/api/extract', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ preset_id: presetId })
        });

        if (!response.ok) throw new Error("Failed to extract document.");
        const result = await response.json();

        renderExtractionResults(result);
    } catch (err) {
        console.error(err);
        alert("Extraction Error: " + err.message);
    }
}

// Handle Custom Document Uploads
async function uploadCustomDocument(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    document.getElementById("canvas-doc-title").innerText = "Uploading & Scanning File...";

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error("Custom upload extraction failed.");
        const result = await response.json();

        renderExtractionResults(result);
    } catch (err) {
        alert("Upload Error: " + err.message);
        document.getElementById("canvas-doc-title").innerText = "Scan Failed";
    }
}

// Renders the OCR Bounding Boxes on the canvas and fills metadata cards
function renderExtractionResults(data) {
    // 1. Update Title and metadata
    document.getElementById("canvas-doc-title").innerText = data.title;
    
    document.getElementById("meta-doc-id").innerText = data.key_values.document_id;
    document.getElementById("meta-date").innerText = data.key_values.date;
    document.getElementById("meta-total").innerText = data.key_values.total_amount;
    document.getElementById("meta-name").innerText = data.key_values.extracted_name;

    // 2. Draw absolute boxes on OCR Canvas
    const canvas = document.getElementById("ocr-canvas");
    canvas.innerHTML = '';

    const tooltip = document.getElementById("canvas-tooltip");

    data.raw_elements.forEach(el => {
        const div = document.createElement("div");
        div.className = `ocr-element ${el.type}`;
        div.style.left = `${el.x}px`;
        div.style.top = `${el.y}px`;
        div.style.width = `${el.w}px`;
        div.style.height = `${el.h}px`;
        div.innerText = el.text;

        // Tooltip bindings
        div.addEventListener("mouseenter", (e) => {
            tooltip.innerHTML = `
                <div class="font-mono text-[9px] space-y-0.5">
                    <div class="text-cyan-400 font-bold">TYPE: ${el.type.toUpperCase()}</div>
                    <div class="text-slate-100 font-semibold mt-1">TEXT: "${el.text}"</div>
                    <div class="text-slate-400 mt-1">Bounds: X=${el.x} Y=${el.y} W=${el.w} H=${el.h}</div>
                </div>
            `;
            tooltip.classList.remove("hidden");
            
            // Position tooltip slightly above/right of the element
            tooltip.style.left = `${el.x + el.w + 5}px`;
            tooltip.style.top = `${el.y - 15}px`;
            
            // Adjust boundaries if leaking right
            if (el.x + el.w + 140 > 500) {
                tooltip.style.left = `${el.x - 145}px`;
            }
        });

        div.addEventListener("mouseleave", () => {
            tooltip.classList.add("hidden");
        });

        canvas.appendChild(div);
    });

    // 3. Render Reconstructed Tables
    const headerRow = document.getElementById("table-headers");
    const tbody = document.getElementById("table-rows");
    
    headerRow.innerHTML = '';
    tbody.innerHTML = '';

    const cells = data.table;
    if (cells.length > 0) {
        // First row as header
        const headers = cells[0];
        const hTr = document.createElement("tr");
        headers.forEach(h => {
            const th = document.createElement("th");
            th.className = "px-4 py-2 font-bold";
            th.innerText = h;
            hTr.appendChild(th);
        });
        headerRow.appendChild(hTr);

        // Sub rows
        for (let i = 1; i < cells.length; i++) {
            const rowData = cells[i];
            const rTr = document.createElement("tr");
            rTr.className = "hover:bg-[#121826]/30";
            
            // Ensure column length matches headers
            headers.forEach((h, colIdx) => {
                const td = document.createElement("td");
                td.className = "px-4 py-2 text-slate-300";
                td.innerText = rowData[colIdx] || "";
                rTr.appendChild(td);
            });
            
            tbody.appendChild(rTr);
        }
    } else {
        headerRow.innerHTML = '<tr><th class="px-4 py-2 text-slate-500 italic">No structured tabular data found</th></tr>';
    }

    // 4. Update JSON payload tab
    document.getElementById("json-block").innerText = JSON.stringify(data, null, 2);
}

// Tab switcher logic
function switchTab(tabName) {
    document.querySelectorAll(".tab-pane").forEach(p => p.classList.add("hidden"));
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.classList.remove("border-cyan-500", "text-cyan-400");
        btn.classList.add("border-transparent", "text-slate-400");
    });

    if (tabName === 'table') {
        document.getElementById("tab-table").classList.remove("hidden");
        document.getElementById("tab-btn-table").classList.add("border-cyan-500", "text-cyan-400");
    } else if (tabName === 'json') {
        document.getElementById("tab-json").classList.remove("hidden");
        document.getElementById("tab-btn-json").classList.add("border-cyan-500", "text-cyan-400");
    }
}
