/**
 * Smart Complaint Management System - Core Client-Side Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Loader Dismissal
    const loader = document.getElementById('loader-overlay');
    if (loader) {
        // Fade out loader smoothly
        setTimeout(() => {
            loader.style.opacity = '0';
            setTimeout(() => {
                loader.remove();
            }, 300);
        }, 400);
    }

    // 2. Dark/Light Mode Theme Toggle
    const themeToggleBtn = document.getElementById('theme-toggle');
    const currentTheme = localStorage.getItem('theme') || 'light';
    
    // Set initial theme
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeIcon(currentTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-theme');
            const target = current === 'dark' ? 'light' : 'dark';
            
            document.documentElement.setAttribute('data-theme', target);
            localStorage.setItem('theme', target);
            updateThemeIcon(target);
        });
    }

    function updateThemeIcon(theme) {
        if (!themeToggleBtn) return;
        const icon = themeToggleBtn.querySelector('i');
        if (icon) {
            if (theme === 'dark') {
                icon.className = 'bi bi-sun-fill';
                themeToggleBtn.title = 'Switch to Light Mode';
            } else {
                icon.className = 'bi bi-moon-stars-fill';
                themeToggleBtn.title = 'Switch to Dark Mode';
            }
        }
    }

    // 3. Sidebar Responsive Toggle
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebar-toggle');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.toggle('active');
        });

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            if (window.innerWidth <= 991.98 && sidebar.classList.contains('active')) {
                if (!sidebar.contains(e.target) && e.target !== sidebarToggle) {
                    sidebar.classList.remove('active');
                }
            }
        });
    }

    // 4. Auto-Dismiss Flash Banners
    const flashAlerts = document.querySelectorAll('.alert-dismissible');
    flashAlerts.forEach(alert => {
        setTimeout(() => {
            // Check if bootstrap's Alert instance exists or use vanilla transition
            alert.classList.add('fade');
            setTimeout(() => alert.remove(), 150);
        }, 5000); // Automatically dismiss after 5 seconds
    });

    // 5. Dynamic Table Filtering and Real-time Search
    const searchInput = document.getElementById('table-search');
    const statusFilter = document.getElementById('filter-status');
    const categoryFilter = document.getElementById('filter-category');
    const complaintsTable = document.getElementById('complaints-table');

    if (complaintsTable && (searchInput || statusFilter || categoryFilter)) {
        const tableRows = complaintsTable.querySelectorAll('tbody tr');

        const filterTable = () => {
            const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
            const selectedStatus = statusFilter ? statusFilter.value : 'all';
            const selectedCategory = categoryFilter ? categoryFilter.value : 'all';

            tableRows.forEach(row => {
                // Read text contents from cells
                const titleText = row.querySelector('.cell-title') ? row.querySelector('.cell-title').textContent.toLowerCase() : '';
                const trackingText = row.querySelector('.cell-tracking') ? row.querySelector('.cell-tracking').textContent.toLowerCase() : '';
                const descText = row.querySelector('.cell-desc') ? row.querySelector('.cell-desc').textContent.toLowerCase() : '';
                
                const statusAttr = row.getAttribute('data-status') || '';
                const categoryAttr = row.getAttribute('data-category') || '';

                const matchesQuery = query === '' || 
                                     titleText.includes(query) || 
                                     trackingText.includes(query) ||
                                     descText.includes(query);
                                     
                const matchesStatus = selectedStatus === 'all' || statusAttr.toLowerCase() === selectedStatus.toLowerCase();
                const matchesCategory = selectedCategory === 'all' || categoryAttr.toLowerCase() === selectedCategory.toLowerCase();

                if (matchesQuery && matchesStatus && matchesCategory) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        };

        if (searchInput) searchInput.addEventListener('input', filterTable);
        if (statusFilter) statusFilter.addEventListener('change', filterTable);
        if (categoryFilter) categoryFilter.addEventListener('change', filterTable);
    }

    // 6. Dynamic Table Column Sorting
    const sortableHeaders = document.querySelectorAll('.table-modern th[data-sort]');
    if (sortableHeaders.length > 0 && complaintsTable) {
        sortableHeaders.forEach(header => {
            header.style.cursor = 'pointer';
            header.addEventListener('click', () => {
                const sortBy = header.getAttribute('data-sort');
                const isAscending = header.classList.contains('sort-asc');
                
                // Clear directions on all headers
                sortableHeaders.forEach(h => h.classList.remove('sort-asc', 'sort-desc'));
                
                // Toggle direction
                const direction = isAscending ? 'desc' : 'asc';
                header.classList.add(direction === 'asc' ? 'sort-asc' : 'sort-desc');

                const tbody = complaintsTable.querySelector('tbody');
                const rows = Array.from(tbody.querySelectorAll('tr'));

                rows.sort((rowA, rowB) => {
                    let cellValA = rowA.querySelector(`[data-field="${sortBy}"]`).textContent.trim();
                    let cellValB = rowB.querySelector(`[data-field="${sortBy}"]`).textContent.trim();

                    // Check if value is a date
                    if (sortBy === 'date') {
                        return direction === 'asc' 
                            ? new Date(cellValA) - new Date(cellValB)
                            : new Date(cellValB) - new Date(cellValA);
                    }
                    
                    // Natural string/number comparison
                    return direction === 'asc'
                        ? cellValA.localeCompare(cellValB, undefined, { numeric: true, sensitivity: 'base' })
                        : cellValB.localeCompare(cellValA, undefined, { numeric: true, sensitivity: 'base' });
                });

                // Re-append sorted rows
                rows.forEach(row => tbody.appendChild(row));
            });
        });
    }
});
