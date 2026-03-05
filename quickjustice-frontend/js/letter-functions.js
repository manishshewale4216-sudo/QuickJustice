// Legal Letter Functions for AI Analysis Page

// Global variables
window.currentLetter = '';
window.currentComplaint = null;

// View Letter Modal
window.viewLetter = function (letter, complaint) {
    console.log('viewLetter called - Opening modal');
    window.currentLetter = letter;
    window.currentComplaint = complaint;

    // Populate modal content
    $('#letterText').html('<pre style="white-space: pre-wrap; font-family: \'Times New Roman\', serif; font-size: 14px;">' + letter.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>');

    // Show modal
    const modalEl = document.getElementById('letterModal');
    if (modalEl) {
        const modal = new bootstrap.Modal(modalEl);
        modal.show();
        console.log('Modal opened successfully');
    } else {
        console.error('Modal element not found!');
        alert('Error: Modal not found on page');
    }
};

// Download Letter as PDF
window.downloadLetter = function () {
    console.log('Downloading letter as PDF...');
    const element = document.getElementById('letterContent');
    const opt = {
        margin: 1,
        filename: `Complaint_${window.currentComplaint.id}_Legal_Letter.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'cm', format: 'a4', orientation: 'portrait' }
    };
    html2pdf().set(opt).from(element).save();
};

// Print Letter
window.printLetter = function () {
    console.log('Printing letter...');
    const printWindow = window.open('', '', 'height=600,width=800');
    printWindow.document.write('<html><head><title>Legal Complaint Letter</title>');
    printWindow.document.write('<style>body{font-family: "Times New Roman", serif; padding: 2cm; font-size: 14px;} pre{white-space: pre-wrap;}</style>');
    printWindow.document.write('</head><body>');
    printWindow.document.write('<pre>' + window.currentLetter.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>');
    printWindow.document.write('</body></html>');
    printWindow.document.close();
    printWindow.print();
};

// Share via Email
window.shareEmail = function () {
    const subject = encodeURIComponent('Cyber Crime Complaint - ID: ' + window.currentComplaint.id);
    const body = encodeURIComponent(window.currentLetter);
    window.location.href = `mailto:?subject=${subject}&body=${body}`;
};

// Share via WhatsApp
window.shareWhatsApp = function () {
    const text = encodeURIComponent(window.currentLetter);
    window.open(`https://wa.me/?text=${text}`, '_blank');
};

// Copy to Clipboard
window.copyLetter = function () {
    navigator.clipboard.writeText(window.currentLetter).then(() => {
        alert('✅ Letter copied to clipboard!');
    }).catch(err => {
        console.error('Copy failed:', err);
        alert('Failed to copy. Please try again.');
    });
};

console.log('✅ Legal letter functions loaded globally');
