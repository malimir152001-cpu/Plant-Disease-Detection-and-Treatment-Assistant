(() => {
    const key = "plantcare.v1.uploads";
    const read = () => JSON.parse(localStorage.getItem(key) || "[]");
    const write = rows => localStorage.setItem(key, JSON.stringify(rows.slice(0,100)));
    window.recordUpload = data => {
        if (data.history_warning) return data.history_warning;
        if (data.history_mode === "browser" && data.history_entry) {
            try { write([data.history_entry, ...read()]); }
            catch { return "Could not save history. Check this browser’s storage settings."; }
        }
        return "";
    };
    const get = id => document.getElementById(id);
    if (!get("historyPage")) return;
    const cloud = get("historyPage").dataset.mode === "postgres";
    const msg = get("historyMessage");
    function draw(record, rejected) {
        const row = get(rejected ? "rejectedRows" : "acceptedRows").insertRow();
        const img = document.createElement("img");
        img.alt = rejected ? "Rejected upload" : "Plant leaf";
        img.className = "history-image";
        img.loading = "lazy";
        if (record.thumbnail.startsWith("data:image/jpeg;base64,")) img.src = record.thumbnail;
        row.insertCell().appendChild(img);
        const fields = rejected ? ["Rejected", record.message] :
            [record.plant_name,record.disease_name,Number(record.confidence).toFixed(2)+"%"];
        for (const text of [...fields,new Date(record.created_at).toLocaleString()]) {
            row.insertCell().textContent = text;
        }
        const btn=document.createElement("button");
        btn.type="button";
        btn.className="secondary-button";
        btn.textContent="Delete";
        btn.onclick=async () => {
            if (!confirm("Delete this history entry?")) return;
            btn.disabled=true;
            try {
                if (cloud) {
                    const res=await fetch("/api/history/"+encodeURIComponent(record.id), {method:"DELETE"});
                    if (!res.ok) throw Error("Could not delete record.");
                } else write(read().filter(r=>r.id!==record.id));
                await refresh();
            } catch {
                btn.disabled=false;
                msg.textContent="Could not delete the record. Try again.";
            }
        };
        row.insertCell().appendChild(btn);
    }
    async function refresh() {
        try {
            let data;
            if (cloud) {
                const res=await fetch("/api/history",{cache:"no-store"});
                if (!res.ok) throw Error();
                data=await res.json();
            } else {
                const records=read();
                data={predictions:records.filter(r=>r.status==="Analyzed"),
                    rejected_uploads:records.filter(r=>r.status==="Rejected")};
            }
            get("acceptedRows").replaceChildren();
            get("rejectedRows").replaceChildren();
            get("acceptedCount").textContent=data.predictions.length;
            get("rejectedCount").textContent=data.rejected_uploads.length;
            get("noResults").hidden=!!data.predictions.length;
            get("rejectedPanel").hidden=!data.rejected_uploads.length;
            data.predictions.forEach(r=>draw(r,false));
            data.rejected_uploads.forEach(r=>draw(r,true));
            msg.textContent="";
        } catch { msg.textContent="Could not load saved history. Check your connection or storage settings."; }
    }
    window.addEventListener("pageshow",refresh);
    window.addEventListener("storage",refresh);
})();
