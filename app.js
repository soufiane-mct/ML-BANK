document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const tableBody = document.getElementById('transaction-table-body');
    const totalScannedEl = document.getElementById('total-scanned');
    const flaggedCountEl = document.getElementById('flagged-count');
    const riskExposureEl = document.getElementById('risk-exposure');
    const statusMsg = document.getElementById('status-msg');
    const modal = document.getElementById('details-modal');
    const modalBody = document.getElementById('modal-body');
    const closeBtn = document.querySelector('.close-btn');

    let totalScanned = 0;
    let flaggedCount = 0;
    let riskExposure = 0;

    closeBtn.onclick = () => modal.style.display = "none";
    window.onclick = (e) => { if (e.target == modal) modal.style.display = "none"; };

    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.style.borderColor = 'var(--primary)'; });
    dropZone.addEventListener('dragleave', () => dropZone.style.borderColor = 'var(--border)');
    dropZone.addEventListener('drop', (e) => { e.preventDefault(); const files = e.dataTransfer.files; if (files.length) handleFile(files[0]); });
    fileInput.addEventListener('change', (e) => { if (e.target.files.length) handleFile(e.target.files[0]); });

    function handleFile(file) {
        statusMsg.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Analyzing Professional Dataset...`;
        const reader = new FileReader();
        reader.onload = (e) => processData(e.target.result);
        reader.readAsText(file);
    }

    function processData(content) {
        let transactions = [];
        try {
            const trimmed = content.trim();
            if (trimmed.startsWith('[') || trimmed.startsWith('{')) {
                transactions = JSON.parse(trimmed);
            } else {
                const lines = trimmed.split('\n').map(l => l.split(','));
                const headers = lines[0];
                transactions = lines.slice(1).map(row => {
                    let obj = {};
                    headers.forEach((h, i) => obj[h.trim()] = row[i]);
                    return obj;
                });
            }
        } catch (e) {
            statusMsg.innerHTML = `<span style="color: var(--danger)">Parsing Error.</span>`;
            return;
        }

        totalScanned = 0; flaggedCount = 0; riskExposure = 0;
        tableBody.innerHTML = '';
        statusMsg.innerHTML = `<span style="color: var(--primary)">Engine online. Processing ${transactions.length} detailed records...</span>`;

        transactions.forEach((tx, index) => {
            if (!tx.transaction_id) return;
            setTimeout(() => {
                addRow(tx);
                totalScanned++;
                if (tx.criticite === 'CRITICAL' || tx.criticite === 'HIGH') {
                    flaggedCount++;
                    riskExposure += parseFloat(tx.montant) || 0;
                }
                updateStats();
            }, index * 30);
        });
    }

    function addRow(tx) {
        const row = document.createElement('tr');
        row.style.cursor = 'pointer';
        row.onclick = () => showDetails(tx);

        row.innerHTML = `
            <td style="color: #888; font-size: 0.7rem;">${tx.alerte_id || 'N/A'}</td>
            <td>
                <div style="font-weight: 600;">${tx.client_id}</div>
                <div style="font-size: 0.7rem; color: #666;">${tx.profession} | ${tx.ville}</div>
            </td>
            <td>
                <div style="font-weight: 500;">${tx.type_operation}</div>
                <div style="font-size: 0.7rem; color: #666;">${tx.canal}</div>
            </td>
            <td style="max-width: 200px; font-size: 0.75rem; color: #aaa;">
                ${tx.motif_principal}
            </td>
            <td style="font-weight: 700;">${parseFloat(tx.montant).toLocaleString()} ${tx.devise}</td>
            <td>
                <div style="width: 50px; height: 4px; background: #333; border-radius: 2px;">
                    <div style="width: ${tx.score_total}%; height: 100%; background: var(--primary);"></div>
                </div>
                <div style="font-size: 0.7rem; margin-top: 2px;">${tx.score_total}%</div>
            </td>
            <td><span class="badge badge-${tx.criticite}">${tx.criticite}</span></td>
        `;
        tableBody.prepend(row);
    }

    function showDetails(tx) {
        modalBody.innerHTML = `
            <h2 style="margin-bottom: 1.5rem; color: var(--primary)">Détails de l'Analyse Client</h2>
            <div class="profile-grid">
                <div>
                    <h3 style="font-size: 0.9rem; margin-bottom: 1rem; color: #888;">Profil Client</h3>
                    <div class="info-box">
                        <div class="info-label">ID Client</div><div class="info-value">${tx.client_id}</div>
                        <div class="info-label" style="margin-top:10px">Age & Ville</div><div class="info-value">${tx.age} ans, ${tx.ville}</div>
                        <div class="info-label" style="margin-top:10px">Profession & Revenu</div><div class="info-value">${tx.profession} (${tx.revenu_mensuel} MAD/mois)</div>
                    </div>
                </div>
                <div>
                    <h3 style="font-size: 0.9rem; margin-bottom: 1rem; color: #888;">Heuristiques & Risque</h3>
                    <div class="info-box">
                        <div class="info-label">Règles Déclenchées</div><div class="info-value" style="color: var(--danger)">${tx.regles_declenchees}</div>
                        <div class="info-label" style="margin-top:10px">Score de Confiance</div><div class="info-value">${tx.score_confiance || 'N/A'}/100</div>
                        <div class="info-label" style="margin-top:10px">Fidélité Compte</div><div class="info-value">${tx.age_compte_jours || 'Inconnu'} jours</div>
                    </div>
                </div>
            </div>
            <div style="margin-top: 2rem; border-top: 1px solid #333; padding-top: 1rem;">
                <div class="info-label">Motif d'Alerte Principal</div>
                <p style="font-size: 1.1rem; color: #eee; margin-top: 0.5rem;">${tx.motif_principal}</p>
            </div>
        `;
        modal.style.display = "block";
    }

    function updateStats() {
        totalScannedEl.textContent = totalScanned;
        flaggedCountEl.textContent = flaggedCount;
        riskExposureEl.textContent = riskExposure.toLocaleString() + ' MAD';
    }
});
