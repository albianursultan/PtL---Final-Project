// ============================================================
//  amr_control.js  —  PtL + AMR terkoordinasi
//  AMR jalan ke rak -> tunggu operator selesai (lapor) -> rak berikutnya
//  -> setelah rak terakhir, balik ke Home/Stage -> order selesai.
//  Tempel isi file ini ke dalam <script> dashboard.
// ============================================================

const PI_IP   = "192.168.0.150";          // IP robot partner
const AMR_URL = `http://${PI_IP}:5000`;

// CA* pakai "Base", robot partner pakai "Home" -> terjemahkan
function node2amr(n) { return (n === "Base") ? "Home" : n; }

async function amrStatus() {
    const r = await fetch(`${AMR_URL}/status`);
    return r.json();   // {nav_status, current_target, pose, speed_mmps}
}

// kirim robot ke satu node, lalu tunggu sampai "arrived"
function amrPergiKe(node, onStatus) {
    const say = onStatus || console.log;
    return new Promise(async (resolve, reject) => {
        let resp;
        try {
            const r = await fetch(`${AMR_URL}/go_to_rack`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ rack: node2amr(node) })
            });
            resp = await r.json();
        } catch (e) { return reject(new Error("Robot tak terhubung")); }

        if (resp.status === "error") return reject(new Error(resp.message || node));
        say("Robot menuju " + node + "...");

        const timer = setInterval(async () => {
            let s;
            try { s = await amrStatus(); }
            catch (e) { clearInterval(timer); return reject(new Error("Robot tak terhubung")); }
            if (s.nav_status === "arrived" || s.nav_status === "idle") {
                clearInterval(timer); say("Robot sampai di " + node); resolve(s);
            } else if (s.nav_status === "error") {
                clearInterval(timer); reject(new Error("Navigasi gagal di " + node));
            }
        }, 1500);
    });
}

// ============================================================
//  ORKESTRATOR: satu job per order
//  Dipegang per-order supaya lapor bisa "melanjutkan" robot.
// ============================================================
const amrJobs = {};   // order_id -> { sisaRak: [...], orderType, onStatus, selesai }

// Mulai job untuk sebuah order. amrSequence = ["A2","C3"] (rak saja, urut CA*)
async function amrMulaiJob(orderId, rackSequence, orderType, onStatus) {
    const say = onStatus || console.log;
    amrJobs[orderId] = { sisaRak: [...rackSequence], orderType, onStatus: say };

    // langsung berangkat ke rak pertama
    await amrLanjutKeRakBerikut(orderId);
}

// Pindahkan robot ke rak berikutnya dalam antrian job.
async function amrLanjutKeRakBerikut(orderId) {
    const job = amrJobs[orderId];
    if (!job) return;
    const say = job.onStatus;

    if (job.sisaRak.length === 0) {
        // semua rak selesai -> balik ke titik akhir
        const akhir = (job.orderType === 'Picking') ? 'Stage' : 'Base';
        try {
            await amrPergiKe(akhir, say);
            say("Order " + orderId + " SELESAI. Robot di " + akhir + ".");
            // TODO: tandai order Completed di sini kalau mau otomatis
            if (typeof tandaiOrderSelesai === 'function') tandaiOrderSelesai(orderId);
        } catch (e) { say("Gagal kembali ke titik akhir: " + e.message); }
        delete amrJobs[orderId];
        return;
    }

    const rak = job.sisaRak[0];   // rak berikutnya (belum di-pop; di-pop saat lapor)
    try {
        await amrPergiKe(rak, say);
        say("Robot di " + rak + ". Menunggu operator menyelesaikan tugas...");
        // robot DIAM di sini. Lanjut hanya saat lapor dari PtL (lihat hook di bawah).
    } catch (e) {
        say("Gagal ke " + rak + ": " + e.message);
    }
}

// Dipanggil dari handler lapor PtL saat operator selesai di sebuah rak.
// rackNode = node tempat operator baru selesai (mis. "A2").
function amrOperatorSelesai(orderId, rackNode) {
    const job = amrJobs[orderId];
    if (!job) return;
    // buang rak yang baru selesai dari antrian, lalu lanjut
    if (job.sisaRak[0] === rackNode) job.sisaRak.shift();
    amrLanjutKeRakBerikut(orderId);
}