const API_BASE = 'http://localhost:5000';

async function loadFilters() {
    try {
        const response = await fetch(`${API_BASE}/press-releases/filters`);
        const data = await response.json();
        
        const companySelect = document.getElementById('company');
        data.companies.forEach(company => {
            const option = document.createElement('option');
            option.value = company;
            option.textContent = company;
            companySelect.appendChild(option);
        });
        
        const categorySelect = document.getElementById('category');
        data.categories.forEach(category => {
            const option = document.createElement('option');
            option.value = category;
            option.textContent = category;
            categorySelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading filters:', error);
    }
}

async function performSearch() {
    const title = document.getElementById('search').value;
    const company = document.getElementById('company').value;
    const category = document.getElementById('category').value;
    const start_date = document.getElementById('start_date').value;
    const end_date = document.getElementById('end_date').value;
    
    try {
        const response = await fetch(`${API_BASE}/press-releases/search`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                title,
                company,
                category,
                start_date,
                end_date
            })
        });
        
        const data = await response.json();
        displayResults(data.results, data.total);
    } catch (error) {
        console.error('Error searching:', error);
        document.getElementById('results').innerHTML = '<p>Error loading results</p>';
    }
}

function displayResults(results, total) {
    const resultsDiv = document.getElementById('results');
    const countDiv = document.getElementById('results-count');
    
    countDiv.textContent = `Found ${total} results`;
    
    if (results.length === 0) {
        resultsDiv.innerHTML = '<p>No results found</p>';
        return;
    }
    
    resultsDiv.innerHTML = results.map(result => `
        <div class="result-card">
            <div class="result-title">
                <a href="${result.url}" target="_blank">${result.title}</a>
            </div>
            <div class="result-meta">
                <span class="badge">${result.company}</span>
                ${result.category ? `<span class="badge category-badge">${result.category}</span>` : ''}
                <span>${formatDate(result.published_date)}</span>
            </div>
        </div>
    `).join('');
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
}

function clearFilters() {
    document.getElementById('search').value = '';
    document.getElementById('company').value = '';
    document.getElementById('category').value = '';
    document.getElementById('start_date').value = '';
    document.getElementById('end_date').value = '';
    performSearch();
}

document.getElementById('search').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') performSearch();
});

document.getElementById('company').addEventListener('change', performSearch);
document.getElementById('category').addEventListener('change', performSearch);
document.getElementById('start_date').addEventListener('change', performSearch);
document.getElementById('end_date').addEventListener('change', performSearch);

loadFilters();
performSearch();
