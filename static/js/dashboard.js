// LumenTOR Dashboard JavaScript

const API_BASE = '/api';
let categoryChart = null;
let typeChart = null;
let refreshInterval = null;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadInitialData();
    startAutoRefresh();
});

function initializeEventListeners() {
    document.getElementById('startBtn').addEventListener('click', startCrawler);
    document.getElementById('stopBtn').addEventListener('click', stopCrawler);
    document.getElementById('refreshBtn').addEventListener('click', loadInitialData);
    document.getElementById('categoryFilter').addEventListener('change', loadResults);
    document.getElementById('confidenceFilter').addEventListener('input', function(e) {
        document.getElementById('confidenceValue').textContent = parseFloat(e.target.value).toFixed(1);
        loadResults();
    });
}

async function startCrawler() {
    const btn = document.getElementById('startBtn');
    btn.disabled = true;
    btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Starting...';
    
    try {
        const response = await fetch(`${API_BASE}/crawler/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                seed_urls: ['http://3g2upl4pq6kufc4m.onion'],
                max_urls: 20
            })
        });
        const data = await response.json();
        if (response.ok) {
            updateCrawlerStatus(true);
            showNotification('Crawler started successfully!', 'success');
        } else {
            showNotification('Error: ' + data.error, 'danger');
        }
    } catch (error) {
        console.error('Error starting crawler:', error);
        showNotification('Failed to start crawler', 'danger');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-play-circle"></i> Start Crawler';
    }
}

async function stopCrawler() {
    const btn = document.getElementById('stopBtn');
    btn.disabled = true;
    btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Stopping...';
    
    try {
        const response = await fetch(`${API_BASE}/crawler/stop`, {
            method: 'POST'
        });
        const data = await response.json();
        if (response.ok) {
            updateCrawlerStatus(false);
            showNotification('Crawler stopped', 'success');
        }
    } catch (error) {
        console.error('Error stopping crawler:', error);
        showNotification('Failed to stop crawler', 'danger');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-stop-circle"></i> Stop Crawler';
    }
}

function showNotification(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.style.position = 'fixed';
    alertDiv.style.top = '70px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alertDiv);
    setTimeout(() => alertDiv.remove(), 5000);
}

async function updateCrawlerStatus(isRunning) {
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const progress = document.getElementById('crawlerProgress');
    
    if (isRunning) {
        statusDot.classList.add('active');
        statusText.textContent = 'Running';
        progress.style.width = '100%';
    } else {
        statusDot.classList.remove('active');
        statusText.textContent = 'Idle';
        progress.style.width = '0%';
    }
}

async function loadInitialData() {
    await Promise.all([
        loadStats(),
        loadUrls(),
        loadResults(),
        loadBitcoinAddresses(),
        checkCrawlerStatus()
    ]);
}

async function checkCrawlerStatus() {
    try {
        const response = await fetch(`${API_BASE}/crawler/status`);
        const data = await response.json();
        updateCrawlerStatus(data.is_running);
    } catch (error) {
        console.error('Error checking crawler status:', error);
    }
}

async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const data = await response.json();
        
        document.getElementById('totalUrls').textContent = data.total_urls || 0;
        document.getElementById('totalAnalyses').textContent = data.total_analyses || 0;
        document.getElementById('totalBitcoin').textContent = data.total_bitcoin_addresses || 0;
        document.getElementById('highConfidence').textContent = data.high_confidence_detections || 0;
        
        // Update charts
        updateCategoryChart(data.category_breakdown || {});
        updateTypeChart(data.analysis_type_breakdown || {});
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

function updateCategoryChart(categoryData) {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    if (categoryChart) {
        categoryChart.destroy();
    }
    
    const labels = Object.keys(categoryData);
    const values = Object.values(categoryData);
    const colors = {
        'drugs': '#e74c3c',
        'weapons': '#f39c12',
        'fraud': '#9b59b6',
        'normal': '#27ae60'
    };
    
    categoryChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
            datasets: [{
                label: 'Count',
                data: values,
                backgroundColor: labels.map(l => colors[l] || '#667eea'),
                borderColor: labels.map(l => colors[l] || '#667eea'),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

function updateTypeChart(typeData) {
    const ctx = document.getElementById('typeChart').getContext('2d');
    
    if (typeChart) {
        typeChart.destroy();
    }
    
    const labels = Object.keys(typeData);
    const values = Object.values(typeData);
    
    typeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
            datasets: [{
                data: values,
                backgroundColor: ['#3498db', '#f39c12', '#16a085', '#9b59b6'],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

async function loadUrls() {
    try {
        const response = await fetch(`${API_BASE}/urls?per_page=10`);
        const data = await response.json();
        
        const tbody = document.getElementById('urlsTableBody');
        tbody.innerHTML = '';
        
        if (!data.urls || data.urls.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">No URLs crawled yet</td></tr>';
            return;
        }
        
        data.urls.slice(0, 10).forEach(url => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${url.id}</td>
                <td><small><code>${url.url.substring(0, 40)}...</code></small></td>
                <td>${url.title || '<em>Untitled</em>'}</td>
                <td>${new Date(url.discovered_at).toLocaleDateString()}</td>
                <td>
                    <button class="btn btn-sm btn-info" onclick="analyzeUrl(${url.id})" title="Analyze URL">
                        <i class="bi bi-search"></i>
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading URLs:', error);
    }
}

async function analyzeUrl(urlId) {
    try {
        const response = await fetch(`${API_BASE}/analyze/${urlId}`, {
            method: 'POST'
        });
        const data = await response.json();
        if (response.ok) {
            showNotification('Analysis completed!', 'success');
            loadResults();
            loadStats();
        }
    } catch (error) {
        console.error('Error analyzing URL:', error);
        showNotification('Failed to analyze URL', 'danger');
    }
}

async function loadResults() {
    try {
        const category = document.getElementById('categoryFilter').value;
        const minConfidence = document.getElementById('confidenceFilter').value;
        
        let url = `${API_BASE}/results?min_confidence=${minConfidence}&per_page=12`;
        if (category) {
            url += `&category=${category}`;
        }
        
        const response = await fetch(url);
        const data = await response.json();
        
        const container = document.getElementById('resultsContainer');
        container.innerHTML = '';
        
        if (!data.results || data.results.length === 0) {
            container.innerHTML = '<div class="no-data"><i class="bi bi-inbox"></i><p>No detections found</p></div>';
            return;
        }
        
        data.results.forEach(result => {
            const card = document.createElement('div');
            card.className = `result-card ${result.category}`;
            
            const confidencePercent = (result.confidence_score * 100).toFixed(1);
            const categoryColors = {
                'drugs': '#e74c3c',
                'weapons': '#f39c12',
                'fraud': '#8e44ad',
                'normal': '#27ae60'
            };
            
            card.innerHTML = `
                <h6><span class="badge" style="background-color: ${categoryColors[result.category] || '#667eea'}">${result.category.toUpperCase()}</span></h6>
                <p><strong>Confidence:</strong> <span class="badge bg-secondary">${confidencePercent}%</span></p>
                <div class="progress" style="height: 6px;">
                    <div class="progress-bar" style="width: ${confidencePercent}%; background-color: ${categoryColors[result.category] || '#667eea'}"></div>
                </div>
                <p style="margin-top: 10px; font-size: 0.85em;"><strong>Type:</strong> ${result.analysis_type}</p>
                ${result.detected_text ? `<p style="margin-top: 10px; font-size: 0.85em; color: #555; line-height: 1.4;">"${result.detected_text.substring(0, 120)}..."</p>` : ''}
                <p style="margin-top: 10px; font-size: 0.75em; color: #999;"><i class="bi bi-clock"></i> ${new Date(result.analyzed_at).toLocaleString()}</p>
            `;
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading results:', error);
    }
}

async function loadBitcoinAddresses() {
    try {
        const response = await fetch(`${API_BASE}/bitcoin?per_page=6`);
        const data = await response.json();
        
        const container = document.getElementById('bitcoinContainer');
        container.innerHTML = '';
        
        if (!data.addresses || data.addresses.length === 0) {
            container.innerHTML = '<div class="col-12"><div class="no-data"><i class="bi bi-coin"></i><p>No Bitcoin addresses found</p></div></div>';
            return;
        }
        
        data.addresses.forEach(addr => {
            const col = document.createElement('div');
            col.className = 'col-md-6 col-lg-4';
            
            const card = document.createElement('div');
            card.className = 'bitcoin-card';
            card.innerHTML = `
                <h6 style="margin-bottom: 10px;"><i class="bi bi-coin"></i> Bitcoin Address</h6>
                <div class="address" title="${addr.address}">${addr.address}</div>
                <div class="address-stats">
                    <div class="stat">
                        <span class="stat-label">Type</span>
                        <span class="stat-value" style="font-size: 0.9em;">${addr.address_type}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Txns</span>
                        <span class="stat-value">${addr.transaction_count}</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Sent</span>
                        <span class="stat-value" style="font-size: 0.85em;">${addr.total_sent.toFixed(4)} BTC</span>
                    </div>
                    <div class="stat">
                        <span class="stat-label">Balance</span>
                        <span class="stat-value" style="font-size: 0.85em;">${addr.balance.toFixed(4)} BTC</span>
                    </div>
                </div>
                <button class="btn btn-sm btn-success w-100" onclick="traceBitcoin(${addr.id})" style="margin-top: 12px;">
                    <i class="bi bi-diagram-3"></i> Trace
                </button>
            `;
            col.appendChild(card);
            container.appendChild(col);
        });
    } catch (error) {
        console.error('Error loading Bitcoin addresses:', error);
    }
}

async function traceBitcoin(addressId) {
    try {
        const response = await fetch(`${API_BASE}/bitcoin/${addressId}/trace`, {
            method: 'POST'
        });
        const data = await response.json();
        showNotification(`Traced ${data.linked_addresses?.length || 0} linked addresses`, 'info');
    } catch (error) {
        console.error('Error tracing Bitcoin:', error);
        showNotification('Failed to trace Bitcoin address', 'danger');
    }
}

function startAutoRefresh() {
    // Refresh every 15 seconds
    refreshInterval = setInterval(() => {
        loadInitialData();
    }, 15000);
}

// Make functions globally available
window.analyzeUrl = analyzeUrl;
window.traceBitcoin = traceBitcoin;

async function updateCrawlerStatus(isRunning) {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.getElementById('statusText');
    
    if (isRunning) {
        statusDot.classList.add('active');
        statusText.textContent = 'Running';
    } else {
        statusDot.classList.remove('active');
        statusText.textContent = 'Stopped';
    }
}

async function loadInitialData() {
    await Promise.all([
        loadStats(),
        loadUrls(),
        loadResults(),
        loadBitcoinAddresses(),
        checkCrawlerStatus()
    ]);
}

async function checkCrawlerStatus() {
    try {
        const response = await fetch(`${API_BASE}/crawler/status`);
        const data = await response.json();
        updateCrawlerStatus(data.is_running);
    } catch (error) {
        console.error('Error checking crawler status:', error);
    }
}

async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const data = await response.json();
        
        document.getElementById('totalUrls').textContent = data.total_urls || 0;
        document.getElementById('totalAnalyses').textContent = data.total_analyses || 0;
        document.getElementById('totalBitcoin').textContent = data.total_bitcoin_addresses || 0;
        document.getElementById('highConfidence').textContent = data.high_confidence_detections || 0;
        
        // Update chart
        updateCategoryChart(data.category_breakdown || {});
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

function updateCategoryChart(categoryData) {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    if (categoryChart) {
        categoryChart.destroy();
    }
    
    const labels = Object.keys(categoryData);
    const values = Object.values(categoryData);
    const colors = {
        'drugs': '#e74c3c',
        'weapons': '#f39c12',
        'fraud': '#9b59b6',
        'normal': '#27ae60'
    };
    
    categoryChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: labels.map(l => colors[l] || '#667eea'),
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

async function loadUrls() {
    try {
        const response = await fetch(`${API_BASE}/urls?per_page=20`);
        const data = await response.json();
        
        const tbody = document.getElementById('urlsTableBody');
        tbody.innerHTML = '';
        
        data.urls.forEach(url => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${url.id}</td>
                <td class="url-cell" title="${url.url}">${url.url}</td>
                <td>${url.title || 'N/A'}</td>
                <td>${url.is_active ? '✓ Active' : '✗ Inactive'}</td>
                <td>${new Date(url.discovered_at).toLocaleString()}</td>
                <td>
                    <button class="btn btn-secondary" onclick="analyzeUrl(${url.id})" style="padding: 5px 10px; font-size: 0.9em;">
                        Analyze
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading URLs:', error);
    }
}

async function analyzeUrl(urlId) {
    try {
        const response = await fetch(`${API_BASE}/analyze/${urlId}`, {
            method: 'POST'
        });
        const data = await response.json();
        if (response.ok) {
            alert('Analysis completed!');
            loadResults();
            loadStats();
        }
    } catch (error) {
        console.error('Error analyzing URL:', error);
        alert('Failed to analyze URL');
    }
}

async function loadResults() {
    try {
        const category = document.getElementById('categoryFilter').value;
        const minConfidence = document.getElementById('confidenceFilter').value;
        
        let url = `${API_BASE}/results?min_confidence=${minConfidence}`;
        if (category) {
            url += `&category=${category}`;
        }
        
        const response = await fetch(url);
        const data = await response.json();
        
        const container = document.getElementById('resultsContainer');
        container.innerHTML = '';
        
        if (data.results.length === 0) {
            container.innerHTML = '<p>No results found</p>';
            return;
        }
        
        data.results.forEach(result => {
            const card = document.createElement('div');
            card.className = `result-card ${result.category}`;
            
            const confidencePercent = (result.confidence_score * 100).toFixed(1);
            
            card.innerHTML = `
                <div class="category-badge ${result.category}">${result.category.toUpperCase()}</div>
                <p><strong>Confidence:</strong> ${confidencePercent}%</p>
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
                </div>
                <p><strong>Type:</strong> ${result.analysis_type}</p>
                ${result.detected_text ? `<p style="margin-top: 10px; font-size: 0.9em; color: #666;">${result.detected_text.substring(0, 150)}...</p>` : ''}
                <p style="margin-top: 10px; font-size: 0.8em; color: #999;">${new Date(result.analyzed_at).toLocaleString()}</p>
            `;
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading results:', error);
    }
}

async function loadBitcoinAddresses() {
    try {
        const response = await fetch(`${API_BASE}/bitcoin`);
        const data = await response.json();
        
        const container = document.getElementById('bitcoinContainer');
        container.innerHTML = '';
        
        if (data.addresses.length === 0) {
            container.innerHTML = '<p>No Bitcoin addresses found</p>';
            return;
        }
        
        data.addresses.forEach(addr => {
            const card = document.createElement('div');
            card.className = 'bitcoin-card';
            card.innerHTML = `
                <div class="bitcoin-address">${addr.address}</div>
                <div class="bitcoin-info">
                    <div>Type: ${addr.address_type}</div>
                    <div>Transactions: ${addr.transaction_count}</div>
                    <div>Balance: ${addr.balance.toFixed(8)} BTC</div>
                    <button class="btn btn-secondary" onclick="traceBitcoin(${addr.id})" style="margin-top: 10px; padding: 5px 10px; font-size: 0.9em;">
                        Trace
                    </button>
                </div>
            `;
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading Bitcoin addresses:', error);
    }
}

async function traceBitcoin(addressId) {
    try {
        const response = await fetch(`${API_BASE}/bitcoin/${addressId}/trace`, {
            method: 'POST'
        });
        const data = await response.json();
        alert(`Traced ${data.linked_addresses.length} linked addresses`);
    } catch (error) {
        console.error('Error tracing Bitcoin:', error);
    }
}

function startAutoRefresh() {
    // Refresh every 10 seconds
    refreshInterval = setInterval(() => {
        loadInitialData();
    }, 10000);
}

// Make functions globally available
window.analyzeUrl = analyzeUrl;
window.traceBitcoin = traceBitcoin;
