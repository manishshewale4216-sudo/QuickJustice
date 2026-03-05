$(document).ready(function () {
    // API Configuration
    const API_BASE = 'http://127.0.0.1:8000/api';

    // 1. Fetch Dashboard Stats
    function fetchDashboardStats() {
        $.ajax({
            url: `${API_BASE}/dashboard/stats/`,
            method: 'GET',
            xhrFields: { withCredentials: true },
            success: function (data) {
                $('#totalComplaints').text(data.total_complaints || 0);
                $('#pendingCount').text(data.pending_count || 0);
                $('#generatedReports').text(data.generated_reports || 0);
            },
            error: function () {
                console.error("Failed to fetch dashboard stats.");
            }
        });
    }

    // 2. Fetch Complaints & Update UI (Table, Charts, Platform)
    function fetchComplaints() {
        $.ajax({
            url: `${API_BASE}/complaints/`,
            method: 'GET',
            xhrFields: { withCredentials: true },
            success: function (complaints) {
                updateRecentActivityTable(complaints);
                initializeCharts(complaints);
                updatePlatformAnalytics(complaints);
            },
            error: function () {
                console.error("Failed to fetch complaints.");
            }
        });
    }

    function updateRecentActivityTable(complaints) {
        const tbody = $('table tbody');
        if (!complaints || complaints.length === 0) {
            tbody.html('<tr><td colspan="5" class="text-center py-4 text-secondary">No recent activity found.</td></tr>');
            return;
        }

        let html = '';
        // Sort by created_at descending and take latest 5
        const latest = [...complaints].sort((a, b) => new Date(b.created_at) - new Date(a.created_at)).slice(0, 5);

        latest.forEach(comp => {
            const statusClass = comp.status === 'pending' ? 'badge-status-pending' :
                comp.status === 'analyzing' ? 'badge-status-analyzing' :
                    'badge-status-completed';
            const date = new Date(comp.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

            html += `
        <tr>
          <td class="ps-4 font-monospace small">#${comp.tracking_id || 'N/A'}</td>
          <td><span class="badge bg-light text-dark border">${comp.category}</span></td>
          <td class="small text-secondary">${date}</td>
          <td><span class="badge rounded-pill ${statusClass}">${comp.status.charAt(0).toUpperCase() + comp.status.slice(1)}</span></td>
          <td class="pe-4"><a href="AI analysis.html" class="btn btn-sm btn-light border"><i class="fas fa-eye"></i></a></td>
        </tr>`;
        });
        tbody.html(html);
    }

    function initializeCharts(complaints) {
        const counts = {};
        if (complaints) {
            complaints.forEach(c => {
                counts[c.category] = (counts[c.category] || 0) + 1;
            });
        }

        const labels = Object.keys(counts);
        const data = Object.values(counts);

        const canvas = document.getElementById('categoryChart');
        if (canvas) {
            const ctx = canvas.getContext('2d');
            if (window.myChart) {
                window.myChart.destroy();
            }

            window.myChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels.length ? labels : ['No Data'],
                    datasets: [{
                        label: 'Incident Volume',
                        data: data.length ? data : [0],
                        backgroundColor: 'rgba(13, 110, 253, 0.7)',
                        borderRadius: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: {
                                display: false
                            },
                            ticks: {
                                stepSize: 1
                            }
                        },
                        x: {
                            grid: {
                                display: false
                            }
                        }
                    }
                }
            });
        }
    }

    function updatePlatformAnalytics(complaints) {
        const platforms = {
            'Social Media': 0,
            'Banking/Financial': 0,
            'E-Commerce': 0,
            'Others': 0
        };
        const total = (complaints || []).length;

        if (total === 0) return;

        complaints.forEach(c => {
            const desc = (c.description || "").toLowerCase();
            if (desc.includes('facebook') || desc.includes('instagram') || desc.includes('whatsapp') || desc.includes('social')) platforms['Social Media']++;
            else if (desc.includes('bank') || desc.includes('transaction') || desc.includes('upi') || desc.includes('otp')) platforms['Banking/Financial']++;
            else if (desc.includes('amazon') || desc.includes('flipkart') || desc.includes('order')) platforms['E-Commerce']++;
            else platforms['Others']++;
        });

        Object.keys(platforms).forEach(p => {
            const val = platforms[p];
            const percent = Math.round((val / total) * 100);
            const barContainer = $(`.fw-medium:contains("${p}")`).closest('.mb-4, .mb-0');
            const bar = barContainer.find('.progress-bar');
            const text = $(`.fw-medium:contains("${p}")`).next('.fw-bold');

            if (bar.length) bar.css('width', `${percent}%`);
            if (text.length) text.text(`${percent}%`);
        });
    }

    // 3. Fetch News
    function fetchNews() {
        $.ajax({
            url: `${API_BASE}/news/`,
            method: 'GET',
            success: function (data) {
                const marquee = $('#safety-marquee');
                if (data && data.length > 0) {
                    let content = '';
                    data.forEach(function (item) {
                        let icon = 'fas fa-bullhorn';
                        let color = 'text-primary';
                        if (item.title.toLowerCase().includes('alert')) {
                            icon = 'fas fa-exclamation-triangle';
                            color = 'text-danger';
                        } else if (item.title.toLowerCase().includes('tip')) {
                            icon = 'fas fa-lightbulb';
                            color = 'text-success';
                        }
                        content += `<span class="me-5"><i class="${icon} ${color} me-1"></i> <strong>${item.title}:</strong> ${item.content}</span>`;
                    });
                    marquee.html(content);
                }
            }
        });
    }

    // Initial Data Load
    fetchDashboardStats();
    fetchComplaints();
    fetchNews();
});
