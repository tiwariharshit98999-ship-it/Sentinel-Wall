document.addEventListener('DOMContentLoaded', function() {
    console.log("AI Defense Dashboard: Professional Command Center Active...");

    // --- 1. TAB SWITCHING LOGIC ---
    window.showSection = function(sectionId) {
        // Sabhi sections hide karo
        document.querySelectorAll('.content-section').forEach(section => {
            section.style.display = 'none';
        });

        // Selected section dikhao
        const activeSection = document.getElementById(sectionId + '-section');
        if (activeSection) {
            activeSection.style.display = 'block';
        }

        // Sidebar active link update
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        event.currentTarget.classList.add('active');

        // Specific section data load karo
        if (sectionId === 'user-activity') fetchUserActivity();
        if (sectionId === 'threat-logs') fetchDetailedLogs();
    };

    // --- 2. CHART SETUP ---
    const ctx = document.getElementById('attackChart').getContext('2d');
    let attackChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Threat Intensity',
                data: [],
                borderColor: '#00d2ff',
                backgroundColor: 'rgba(0, 210, 255, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });

    // --- 3. LIVE TRAFFIC SIMULATION ---
    function startLiveTraffic() {
        const stream = document.getElementById('traffic-stream');
        const paths = ['/login', '/api/stats', '/dashboard', '/admin/config', '/api/user-activity'];

        setInterval(() => {
            if (document.getElementById('live-traffic-section').style.display === 'block') {
                const p = document.createElement('p');
                const time = new Date().toLocaleTimeString();
                const ip = `192.168.1.${Math.floor(Math.random() * 255)}`;
                const path = paths[Math.floor(Math.random() * paths.length)];

                p.className = "mb-1 small";
                p.innerHTML = `<span class="text-muted">[${time}]</span> <span class="text-info">INCOMING:</span> <span class="text-warning">${ip}</span> requested <span class="text-success">${path}</span>`;

                stream.appendChild(p);
                stream.scrollTop = stream.scrollHeight;
                if (stream.children.length > 20) stream.removeChild(stream.firstChild);
            }
        }, 1500);
    }

    // --- 4. DATA FETCHING FUNCTIONS ---
    function updateAnalytics() {
        fetch('/api/stats')
            .then(res => res.json())
            .then(data => {
                document.getElementById('total-count').textContent = data.total;
                document.getElementById('high-risk-count').textContent = data.high;
                document.getElementById('medium-risk-count').textContent = data.medium;
                document.getElementById('safe-count').textContent = data.safe + "%";

                if (data.graph && data.graph.length > 0) {
                    attackChart.data.labels = data.graph.map(item => item[0].split(' ')[1]).reverse();
                    attackChart.data.datasets[0].data = data.graph.map(item => item[1]).reverse();
                    attackChart.update();
                }
            });
    }

    function fetchUserActivity() {
        fetch('/api/user-activity')
            .then(res => res.json())
            .then(data => {
                const tbody = document.getElementById('user-activity-table');
                tbody.innerHTML = data.map(log => `
                    <tr>
                        <td><small>${log[3]}</small></td>
                        <td><small class="text-info">${log[1]}</small></td>
                        <td><small>${log[2]}</small></td>
                    </tr>
                `).join('');
            });
    }

    function fetchDetailedLogs() {
        fetch('/api/logs')
            .then(res => res.json())
            .then(data => {
                const tbody = document.getElementById('full-threat-table');
                tbody.innerHTML = data.map(log => `
                    <tr>
                        <td><small>${log[5]}</small></td>
                        <td><small class="text-info">${log[1]}</small></td>
                        <td><code class="text-warning" style="font-size:0.7rem;">${log[2]}</code></td>
                        <td><span class="badge-risk ${log[4]=='High'?'bg-high':'bg-med'}">${log[4]}</span></td>
                    </tr>
                `).join('');
            });
    }

    // --- 5. INITIALIZE ---
    startLiveTraffic();
    setInterval(updateAnalytics, 5000);
    updateAnalytics();
});